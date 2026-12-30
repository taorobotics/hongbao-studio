"""Exercise the image generator and Skill dialog in Chrome without a live API."""

import base64
import json
import re
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
SITE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT
BASE = "https://example.test/v1"
API = BASE + "/images/generations"
IMAGE = "https://cdn.example.test/art.jpg"
KEY = "mock-key-for-offline-playwright"
MODEL = "mock-image-model"
IDEA = "月光下的青山里站着两只小羊"
SIZE = "1024x1536"
JPEG = (ROOT / "examples/moon-cover.jpg").read_bytes()
ENCODED = base64.b64encode(JPEG).decode("ascii")
CORS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "authorization, content-type",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
}


def download(page, selector):
    with page.expect_download() as event:
        page.locator(selector).click()
    data = event.value.path().read_bytes()
    assert KEY.encode() not in data
    return data


def check(context):
    calls, pending, unexpected, errors = [], [], [], []
    mode = None

    def respond(route):
        req = route.request
        if req.url not in (API, IMAGE) or not mode:
            unexpected.append((req.method, req.url))
            return route.abort()
        if req.method == "OPTIONS":
            return route.fulfill(status=204, headers=CORS)
        calls.append(req)
        if req.url == IMAGE:
            return route.fulfill(headers=CORS, content_type="image/jpeg", body=JPEG)
        if mode == "pending":
            # Keep the request in flight until the user cancels it.
            pending.append(route)
            return
        if mode == "unauthorized":
            return route.fulfill(status=401, headers=CORS,
                                 json={"error": {"message": "private-upstream-text " + KEY}})
        item = {"url": IMAGE} if mode == "url" else {"b64_json": ENCODED}
        route.fulfill(headers=CORS, json={"data": [item]})

    # No HTTP(S) request can pass through to a real host, even after a redirect.
    context.route(re.compile(r"^https?://"), respond)
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(10_000)
    page.add_init_script("""
        window.prompts = [];
        Object.defineProperty(navigator, 'clipboard', {value: {
            writeText: async text => window.prompts.push(text)
        }});
        const originalFetch = window.fetch;
        window.abortedRequests = 0;
        window.fetch = function (resource, options) {
            const signal = options?.signal || resource?.signal;
            signal?.addEventListener("abort", () => window.abortedRequests++, {once:true});
            return originalFetch.call(this, resource, options);
        };
    """)
    page.goto((SITE / "index.html").as_uri(), wait_until="networkidle")
    el = page.locator

    def check_privacy():
        storage = page.evaluate("() => JSON.stringify([localStorage, sessionStorage, location.href])")
        assert KEY not in storage and KEY not in el("body").inner_text()
        assert not unexpected, unexpected
        assert not errors, errors

    el("#showSkill").click()
    expect(el("#skill")).to_be_visible()
    expect(el("#installation")).to_contain_text("hongbao-studio")
    expect(el("#installation")).to_contain_text("--list")
    expect(el("#copyInstall")).to_be_visible()
    expect(el("#prompt")).to_contain_text("hongbao-studio")
    el("#copyInstall").click()
    el("#copy").click()
    guides = page.evaluate("window.prompts")
    assert guides == [el("#installation").text_content(), el("#prompt").text_content()]
    assert "file:" not in guides[0] and "--list" in guides[0] and "青山共月" in guides[1]
    page.keyboard.press("Escape")
    expect(el("#skill")).to_be_hidden()

    el("#generate").click()
    expect(el("#creator")).to_be_visible()
    el("#provider").select_option("lino")
    el("#artStyles button").nth(1).click()
    el("#copyIdea").click()
    assert "青绿" in page.evaluate("window.prompts.at(-1)")
    el("#makeArt").click()
    expect(el("#aiNote")).to_contain_text("API Key")
    el("#apiKey").fill(KEY)
    el("#provider").select_option("openai")
    expect(el("#apiKey")).to_have_value("")
    el("#provider").select_option("custom")
    el("#base").fill("https://other.example.test/v1")
    el("#apiKey").fill(KEY)
    el("#base").fill(BASE + "/")
    expect(el("#apiKey")).to_have_value("")
    el("#base").fill("http://unsafe.example.test/v1")
    el("#apiKey").fill(KEY)
    el("#makeArt").click()
    expect(el("#aiNote")).to_contain_text("HTTPS")
    check_privacy()

    def generate(case):
        nonlocal mode
        mode = case
        calls.clear()
        el("#provider").select_option("custom")
        el("#base").fill(BASE + "/")
        el("#model").fill(MODEL)
        el("#size").select_option(SIZE)
        el("#idea").fill(IDEA)
        el("#apiKey").fill(KEY)
        with page.expect_request(lambda r: r.url == API and r.method == "POST"):
            el("#makeArt").click()
        if case == "pending":
            expect(el("#stopArt")).to_be_visible()
            expect(el("#makeArt")).to_be_disabled()
            before = page.evaluate("window.abortedRequests")
            el("#stopArt").click()
            page.wait_for_function("n => window.abortedRequests > n", arg=before)
            pending.pop().abort("aborted")
        elif case == "unauthorized":
            expect(el("#aiNote")).to_contain_text(re.compile("401|密钥|权限|Key", re.I))
            assert "private-upstream-text" not in el("#aiNote").inner_text()
        else:
            expect(el("#useArt")).to_be_visible()
            expect(el("#useArt")).to_be_enabled()
        expect(el("#makeArt")).to_be_enabled()
        assert [r.url for r in calls] == ([API, IMAGE] if case == "url" else [API])
        request = calls[0]
        assert request.headers.get("authorization") == "Bearer " + KEY
        assert request.headers["content-type"].startswith("application/json")
        body = request.post_data_json
        assert set(body) == {"model", "prompt", "size", "n"}
        assert body["model"] == MODEL and body["size"] == SIZE and body["n"] == 1
        assert IDEA in body["prompt"] and KEY not in request.post_data
        if case == "url":
            assert calls[1].method == "GET"
            assert not {"authorization", "cookie"}.intersection(calls[1].headers)
        check_privacy()

    generate("unauthorized")
    generate("pending")
    generate("url")
    assert download(page, "#original") == JPEG
    el("#creator .close").click()
    expect(el("#creator")).to_be_hidden()
    expect(el("#apiKey")).to_have_value("")
    el("#generate").click()
    generate("base64")
    assert download(page, "#original") == JPEG
    el("#useArt").click()
    expect(el("#creator")).to_be_hidden()
    expect(el("#edit")).to_be_visible()
    cover = download(page, "#cover")
    with Image.open(BytesIO(cover)) as image:
        assert image.format == "JPEG" and image.size == (957, 1278)
        assert len(cover) <= 500_000
        image.verify()
    recipe = json.loads(download(page, "#saveRecipe"))
    assert recipe["art"] == "custom"
    assert set(recipe) == {"v", "template", "art", "wish", "zoom", "x", "y", "space"}
    check_privacy()
    page.reload(wait_until="networkidle")
    el("#generate").click()
    expect(el("#apiKey")).to_have_value("")
    check_privacy()
    print("Chrome passed: Skill, key isolation, 401, cancellation, URL, base64, JPG and JSON")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        try:
            check(browser.new_context(service_workers="block", reduced_motion="reduce",
                                      viewport={"width": 390, "height": 844}))
        finally:
            browser.close()
