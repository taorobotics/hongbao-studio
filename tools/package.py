"""Build the offline source, Skill and media archives from public project files."""
from pathlib import Path
import shutil
from zipfile import ZipFile, ZIP_DEFLATED
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/hongbao-studio"
OUT = ROOT / "output"
sys.path.insert(0, str(SKILL / "scripts"))
from studio import render


def release(name, parent, paths):
    archive = OUT / name
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
        for rel in paths:
            item = parent / rel
            files = sorted(item.rglob("*")) if item.is_dir() else [item]
            for file in files:
                path = file.relative_to(parent)
                if "__pycache__" in path.parts or file.is_dir() or file.suffix == ".pyc":
                    continue
                if file.is_symlink() or not file.resolve().is_relative_to(parent):
                    raise ValueError(f"Unexpected path: {file}")
                bundle.write(file, Path("hongbao-studio") / path)
    with ZipFile(archive) as check:
        if check.testzip():
            raise ValueError(f"Invalid archive: {name}")
        print(archive, len(check.namelist()), "files")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if (ROOT/"index.html").read_text(encoding="utf-8") != render():
        raise SystemExit("Update index.html from the latest studio.py build first.")
    release("hongbao-studio.zip", ROOT, (
        ".gitattributes", ".gitignore", ".github/readme", ".github/workflows/pages.yml", "index.html", "README.md",
        "ASSETS.md", "PLAN.md", "LICENSE", "preview.png", "example-moon.json",
        "skills/hongbao-studio", "tests/check_ui.py", "tests/check_skill.py",
        "tools/package.py", "tools/subset_fonts.py", "tools/motion", "examples",
        "tools/local_studio.py", "tests/check_generator.py", "tests/check_local_studio.py",
        "tests/check_languages.py"
    ))
    release("hongbao-studio-skill.zip", SKILL, ("SKILL.md", "agents", "assets", "scripts/studio.py"))
    # Only public assets belong in the Pages artifact, never local server settings.
    site = OUT / "site"
    site.mkdir(exist_ok=True)
    (site / "index.html").write_text(render(hosted=True), encoding="utf-8", newline="\n")
    skill_zip = "hongbao-studio-skill.zip"
    shutil.copyfile(OUT / skill_zip, site / skill_zip)
    with ZipFile(OUT / "hongbao-site.zip", "w", compression=ZIP_DEFLATED) as bundle:
        for name in ("index.html", skill_zip):
            bundle.write(site / name, name)
    print(OUT / "hongbao-site.zip")
    media = SKILL / "assets/motion"
    with ZipFile(OUT / "hongbao-motion.zip", "w", compression=ZIP_DEFLATED) as bundle:
        bundle.write(ROOT / "tools/motion/README.md", "README.md")
        for scene in ("gilt", "moon", "persimmon"):
            bundle.write(media / f"{scene}.mp4", f"{scene}.mp4")
            bundle.write(media / f"{scene}-preview.gif", f"GIF/{scene}-preview.gif")
    with ZipFile(OUT / "hongbao-motion.zip") as check:
        if check.testzip():
            raise ValueError("Invalid media archive")
