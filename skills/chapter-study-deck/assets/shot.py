#!/usr/bin/env python3
"""Slides 덱(project/deck.json + deck.css + slides/*.html)을 오프라인으로 그려 4장씩 한 장의 PNG로 저장한다.

    python3 shot.py <덱 루트(project/ 를 담은 폴더)> [출력 폴더]

게시 전에 넘침 · 겹침 · 줄 수 · 화살표 높이를 보는 용도다. 실제 Slides 와 다른 점:
x-icon 은 그려지지 않고(빈 타일), x-connector 는 화살촉 없는 막대로 나오며,
좌표로 놓은 x-connector 는 위치가 맞지 않는다. 웹 글꼴도 불러오지 않는다.
필요: pip install playwright && playwright install chromium
"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

root = pathlib.Path(sys.argv[1]) / "project"
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path(".")
out.mkdir(parents=True, exist_ok=True)
deck = json.loads((root / "deck.json").read_text())

# Slides 의 기본값을 흉내 낸다: 고정 캔버스, 제목 기본 크기, 공백에서만 줄바꿈(keep-all).
base = """* { margin: 0 } body { font: 32px/1.2 sans-serif }
body > section { width: 1920px !important; height: 1080px !important; overflow: hidden !important; box-sizing: border-box !important; position: relative; isolation: isolate }
section[hidden], aside, noscript { display: none !important }
h1 { font-size: 96px; font-weight: 600 } h2 { font-size: 64px; font-weight: 600 } h3 { font-size: 44px; font-weight: 600 }
p, li, h1, h2, h3, td, th { overflow-wrap: break-word; text-wrap: pretty; word-break: keep-all }
x-shape, x-icon, x-embed { display: block }
x-connector { display: block; min-height: 4px; min-width: 4px; background: #232F3E }
.stage, .spacer { min-height: 0 }"""
grid = " body{display:grid;grid-template-columns:960px 960px;gap:12px;background:#888} body > section{zoom:0.5}"
head = ("<!doctype html><meta charset=utf-8><style>" + base + grid + "</style><style>"
        + (root / "deck.css").read_text() + "</style>")
order = deck["order"]

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--host-resolver-rules=MAP * ^NOTFOUND"])
    ctx = browser.new_context(java_script_enabled=False, viewport={"width": 1932, "height": 1092})
    for k in range(0, len(order), 4):
        html = head + "".join((root / "slides" / f"{sid}.html").read_text() for sid in order[k:k + 4])
        page = ctx.new_page()
        first = [True]

        def handle(route, request, html=html, first=first):
            # 첫 요청에만 덱을 돌려주고 나머지(글꼴 등)는 끊는다.
            if request.url == "http://deck.local/" and first[0]:
                first[0] = False
                route.fulfill(content_type="text/html; charset=utf-8", body=html)
            else:
                route.abort("aborted")

        page.route("**/*", handle)
        page.goto("http://deck.local/")
        page.wait_for_timeout(300)
        name = out / f"sheet{k // 4 + 1}.png"
        page.screenshot(path=str(name))
        print(name, order[k:k + 4])
        page.close()
    browser.close()
