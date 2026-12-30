"""Serve the offline studio on loopback with one fixed image-generation endpoint."""
import argparse
import base64
from contextlib import closing
import html
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASE = "https://linoroute.com/v1"
ENDPOINT = "/v1/images/generations"
PACKAGE = "hongbao-studio-skill.zip"
MAX_REQUEST = 64 * 1024
MAX_IMAGE = 15 * 1024 * 1024
MAX_RESPONSE = MAX_IMAGE * 4 // 3 + 1024 * 1024
SIZES = ("1024x1536", "960x1280", "1024x1024")


def checked_url(value, *, upstream=False):
    if not isinstance(value, str) or not value or re.search(r"[\s\\\x00-\x1f\x7f]", value):
        raise ValueError
    value.encode("utf-8")  # Reject unpaired surrogates before sending headers or a response.
    url = urlsplit(value)
    if not url.hostname or url.username is not None or url.port == 0:
        raise ValueError
    if upstream and ("?" in value or "#" in value):
        raise ValueError
    loopback = upstream and url.hostname in ("127.0.0.1", "::1", "localhost")
    if url.scheme != "https" and not (url.scheme == "http" and loopback):
        raise ValueError
    return url


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError
    return fields


def generation_payload(body):
    fields = json.loads(body.decode("utf-8"), object_pairs_hook=unique_fields)
    if not isinstance(fields, dict) or fields.keys() != {"model", "prompt", "size", "n"}:
        raise ValueError
    if type(fields["n"]) is not int or fields["n"] != 1 or fields["size"] not in SIZES:
        raise ValueError
    model, prompt = fields["model"], fields["prompt"]
    if not isinstance(model, str) or not re.fullmatch(r"[a-zA-Z0-9_./:-]{1,128}", model) or model.lower().startswith("sk-"):
        raise ValueError
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 16000 or "\0" in prompt:
        raise ValueError
    return json.dumps(fields, ensure_ascii=False).encode("utf-8")


def image_result(body, key):
    if len(body) > MAX_RESPONSE:
        raise ValueError
    response = json.loads(body.decode("utf-8"))
    items = response.get("data") if isinstance(response, dict) else None
    if not isinstance(items, list) or not items or not isinstance(items[0], dict):
        raise ValueError
    image = items[0].get("b64_json")
    if isinstance(image, str) and image:
        image = re.sub(r"^data:image/(png|jpeg|webp);base64,", "", image, flags=re.I)
        if not image or image == key or len(base64.b64decode(image, validate=True)) > MAX_IMAGE:
            raise ValueError
        return {"data": [{"b64_json": image}]}
    link = items[0].get("url")
    if not isinstance(link, str) or len(link) > 8192 or key in unquote(link):
        raise ValueError
    checked_url(link)
    return {"data": [{"url": link}]}


class StudioServer(ThreadingHTTPServer):
    def __init__(self, *, key, base_url=DEFAULT_BASE, port=8787, root=ROOT):
        self.upstream = checked_url(base_url, upstream=True)
        if key and not re.fullmatch(r"[!-~]+", key):
            raise ValueError
        self.key = key
        self.root = root
        super().__init__(("127.0.0.1", port), StudioHandler)
        self.authority = "127.0.0.1" + (f":{self.server_port}" if self.server_port != 80 else "")
        self.origin = "http://" + self.authority

    def generate(self, payload):
        url = self.upstream
        client = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
        host = "127.0.0.1" if url.scheme == "http" and url.hostname == "localhost" else url.hostname
        path = url.path.rstrip("/")
        if not path.endswith("/images/generations"):
            path += "/images/generations"
        headers = {"Authorization": "Bearer " + self.key, "Content-Type": "application/json"}
        # A single direct request. Never follow redirects or forward browser headers.
        with closing(client(host, url.port, timeout=180)) as connection:
            connection.request("POST", path, payload, headers)
            with connection.getresponse() as response:
                if response.status in (400, 401, 402, 403, 404, 429):
                    return response.status, "图片服务拒绝请求，请检查本地配置、权限和用量。"
                if not 200 <= response.status < 300:
                    return 502, "图片服务请求失败，请检查服务地址与模型配置。"
                return 200, image_result(response.read(MAX_RESPONSE + 1), self.key)


class StudioHandler(BaseHTTPRequestHandler):
    timeout = 15

    def log_message(self, *args):
        pass  # Keep URLs, headers and request content out of logs.

    def send_error(self, code, message=None, explain=None):
        self.reply(code, "不支持此请求。")

    def send_bytes(self, code, data, mime):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def reply(self, code, message):
        value = message if code == 200 else {"error": {"message": message}}
        self.send_bytes(code, json.dumps(value, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def same_origin(self):
        origins = self.headers.get_all("Origin", [])
        return (
            self.headers.get_all("Host") == [self.server.authority]
            and (origins == [self.server.origin] or (self.command == "GET" and not origins))
            and not any(h in self.headers for h in (
                "Authorization", "Proxy-Authorization", "X-Api-Key", "X-Base-URL", "X-Upstream"
            ))
        )

    def do_GET(self):
        if not self.same_origin():
            return self.reply(403, "仅允许从本站访问。")
        package = self.server.root / "output" / PACKAGE
        if self.path == "/" + PACKAGE and package.is_file():
            return self.send_bytes(200, package.read_bytes(), "application/zip")
        if self.path not in ("/", "/index.html"):
            return self.reply(404, "未找到此页面。")
        page = (self.server.root / "index.html").read_bytes()
        host = html.escape(self.server.upstream.hostname, quote=True)
        attrs = " data-skill-package" if package.is_file() else ""
        tag = f'<body data-local-api{attrs} data-service-host="{host}">'
        self.send_bytes(200, page.replace(b"<body>", tag.encode(), 1), "text/html; charset=utf-8")

    def do_POST(self):
        if not self.same_origin():
            return self.reply(403, "仅允许从本站访问。")
        if self.path != ENDPOINT:
            return self.reply(404, "未找到此接口。")
        types = self.headers.get_all("Content-Type", [])
        if len(types) != 1 or not re.fullmatch(r'application/json(?:\s*;\s*charset=(?:utf-8|"utf-8"))?', types[0], re.I):
            return self.reply(415, "仅支持 UTF-8 JSON。")
        lengths = self.headers.get_all("Content-Length", [])
        if ("Transfer-Encoding" in self.headers or "Content-Encoding" in self.headers
                or len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,10}", lengths[0])):
            return self.reply(400, "请提供单一且有效的请求长度。")
        length = int(lengths[0])
        if length > MAX_REQUEST:
            return self.reply(413, "请求超过 64 KiB。")
        try:
            body = self.rfile.read(length)
            if len(body) != length:
                raise ValueError
            payload = generation_payload(body)
        except (ValueError, RecursionError, OSError):
            return self.reply(400, "请检查模型、提示词、尺寸和生成数量。")
        if not self.server.key:
            return self.reply(503, "请设置 HONGBAO_API_KEY 并重启本地服务。")
        try:
            code, message = self.server.generate(payload)
        except TimeoutError:
            return self.reply(504, "图片服务响应超时。")
        except (http.client.HTTPException, OSError, ValueError, RecursionError):
            return self.reply(502, "未获取有效图片，请检查服务配置和图片大小。")
        self.reply(code, message)


def main():
    parser = argparse.ArgumentParser(description="在本机打开岁笺并从环境变量读取图片服务配置")
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("端口范围为 0 到 65535")
    try:
        server = StudioServer(key=os.getenv("HONGBAO_API_KEY", ""),
                              base_url=os.getenv("HONGBAO_BASE_URL", DEFAULT_BASE), port=args.port)
    except ValueError:
        parser.error("请检查 HONGBAO_BASE_URL 和 HONGBAO_API_KEY。上游需使用 HTTPS 或本机回环地址。")
    except OSError:
        parser.error("无法监听本机端口，请使用 --port 指定其他端口。")
    with server:
        print(f"在浏览器打开 {server.origin}/ ，按 Ctrl+C 停止。", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
