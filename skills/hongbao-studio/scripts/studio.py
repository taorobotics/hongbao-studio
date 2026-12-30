"""Package the offline gallery, save a recipe, or extract an original template video."""
import argparse
import base64
import json
from pathlib import Path
import re
import sys

ASSETS = Path(__file__).resolve().parent.parent / "assets"
CATALOG = json.loads((ASSETS / "templates.json").read_text(encoding="utf-8"))
BY_ID = {item["id"]: item for item in CATALOG}
BUILTIN_MOVIES = {"gilt", "moon", "persimmon"}


def movie_bytes(template):
    path = ASSETS / "motion" / f"{template}.mp4"
    if template not in BUILTIN_MOVIES and not path.exists():
        return None
    data = path.read_bytes()
    if data[4:8] != b"ftyp":
        raise ValueError(f"无法识别 MP4，请检查 {path}")
    return data


def image_url(path):
    if path.stat().st_size > 15 * 1024 * 1024:
        raise ValueError("画稿超过 15 MiB，请换一份较小的 JPG 或 PNG")
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        mime = "image/webp"
    else:
        raise ValueError("请提供 JPEG、PNG 或 WebP 画稿")
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


def validate(r):
    if not isinstance(r, dict) or set(r) != {"v","template","art","wish","zoom","x","y","space"}:
        raise ValueError("配方字段应为 v、template、art、wish、zoom、x、y、space")
    if type(r["v"]) is not int or r["v"] != 1 or not isinstance(r["template"], str) or r["template"] not in BY_ID:
        raise ValueError("版本或模板无法识别")
    if r["art"] not in ("example", "custom"):
        raise ValueError("art 仅支持 example 和 custom")
    if not isinstance(r["wish"], str) or not re.fullmatch(r"[^\x00-\x1f\x7f]{1,12}", r["wish"]) or not r["wish"].strip():
        raise ValueError("本试样祝福语为单行 1–12 字")
    for k, a, b in (("zoom", 100, 180), ("x", 0, 100), ("y", 0, 100), ("space", 0, 35)):
        if type(r[k]) is not int or not a <= r[k] <= b:
            raise ValueError(f"{k} 需为 {a} 到 {b} 的整数")
    return r


def embed_asset(match):
    path = ASSETS / match.group(1)
    mime = {".svg": "image/svg+xml", ".woff2": "font/woff2"}[path.suffix]
    # Normalize SVG line endings before encoding so Windows and Linux build the same page.
    data = path.read_text(encoding="utf-8").encode("utf-8") if path.suffix == ".svg" else path.read_bytes()
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


def render(recipe=None, art=None, portal=False, hosted=False):
    catalog = []
    for item in CATALOG:
        template = item["id"]
        src = image_url(ASSETS / f"{template}.png")
        video = movie_bytes(template)
        movie = "data:video/mp4;base64," + base64.b64encode(video).decode("ascii") if video else ""
        preview = ASSETS / "motion" / f"{template}-preview.gif"
        gif = ""
        if video and (template in BUILTIN_MOVIES or preview.is_file()):
            gif = "data:image/gif;base64," + base64.b64encode(preview.read_bytes()).decode("ascii")
        catalog.append(dict(item, src=src, movie=movie, gif=gif))
    locales = {lang: json.loads((ASSETS / "locales" / f"{lang}.json").read_text(encoding="utf-8"))
               for lang in ("en", "ja", "zh-Hant")}
    state = dict(templates=catalog, recipe=recipe, custom=image_url(art) if art else None,
                 locales=locales)
    payload = json.dumps(state, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    shell = (ASSETS / "studio.html").read_text(encoding="utf-8")
    js = "\n".join((ASSETS / f).read_text(encoding="utf-8") for f in ("studio.js", "generator.js"))
    if portal or hosted:
        shell = shell.replace("<body>", "<body data-skill-package>")
    css = (ASSETS / "studio.css").read_text(encoding="utf-8")
    shell = shell.replace("/*STUDIO_STYLE*/", css)
    shell = re.sub(r"\{\{((?:ui|fonts)/[a-z0-9.-]+)\}\}", embed_asset, shell)
    credits = "\n".join(p.read_text(encoding="utf-8") for p in sorted((ASSETS / "fonts").glob("OFL-*.txt")))
    shell = shell.replace("</head>", '<script type="text/plain" id="font-licenses">' + credits + '</script>\n</head>')
    shell = shell.replace("<!--HOME-->", "../index.html" if portal else "https://quizwink.com/")
    download = '<p><a href="hongbao-studio.zip" download>下载源码和 Skill 压缩包</a></p>'
    shell = shell.replace("  <!--PORTAL_DOWNLOAD-->", download if portal else "")
    return shell.replace("/*STUDIO_LOGIC*/", js).replace("<!--STUDIO_STATE-->", payload)


def main():
    parser = argparse.ArgumentParser(description="岁笺 · 打包羊年红包封面离线试样")
    parser.add_argument("--list", action="store_true", help="列出可用的画稿")
    parser.add_argument("--template", choices=list(BY_ID))
    parser.add_argument("--wish")
    parser.add_argument("--recipe", type=Path, help="网页保存的 JSON 配方")
    parser.add_argument("--art", type=Path, help="将指定的本地画稿嵌入离线 HTML")
    parser.add_argument("--portal", action="store_true", help="使用工具箱内的相对路径和源码包入口")
    parser.add_argument("--out", type=Path, help="新建 .html 试样、.json 配方或原版 .mp4，不覆盖已有文件")
    args = parser.parse_args()
    if args.out and args.out.suffix.lower() == ".mp4":
        if not args.template:
            parser.error("提取原版 MP4 需要指定 --template")
        if args.list or args.art or args.recipe or args.portal or args.wish is not None:
            parser.error("提取原版 MP4 仅支持 --template 和 --out，不能套用画稿、配方或祝福")
        video = movie_bytes(args.template)
        if video is None:
            parser.error(f"模板 {args.template} 仅提供静态画稿，暂无原版 MP4")
        with args.out.open("xb") as output:
            output.write(video)
        print(args.out.resolve())
        return
    if args.list:
        for t in CATALOG:
            print(t["id"], t["title"], t["medium"], t["wish"])
        return
    if not args.out or args.out.suffix.lower() not in (".html", ".json"):
        parser.error("请用 --out 指定新的 .html、.json 或 .mp4 文件")
    if args.recipe and args.template:
        parser.error("--recipe 已指定模板，请勿再传 --template")
    recipe = None
    if args.recipe:
        if args.recipe.stat().st_size > 4096:
            raise ValueError("配方超过 4 KiB")
        recipe = validate(json.loads(args.recipe.read_text(encoding="utf-8-sig")))
    elif args.template:
        t = BY_ID[args.template]
        recipe = dict(v=1, template=t["id"], art="example", wish=t["wish"], zoom=100, x=50, y=50, space=t["space"])
    elif args.art or args.wish is not None or args.out.suffix.lower() == ".json":
        parser.error("请指定 --template 或 --recipe")
    if recipe:
        if args.wish is not None:
            recipe["wish"] = args.wish
        if args.art:
            recipe["art"] = "custom"
        validate(recipe)
    if args.out.suffix.lower() == ".json":
        content = json.dumps(recipe, ensure_ascii=False, indent=2) + "\n"
    else:
        if recipe and recipe["art"] == "custom" and not args.art:
            parser.error("这份配方未附原画，请用 --art 指定同一张本地原画")
        content = render(recipe, args.art, args.portal)
    with args.out.open("x", encoding="utf-8") as output:
        output.write(content)
    print(args.out.resolve())


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
