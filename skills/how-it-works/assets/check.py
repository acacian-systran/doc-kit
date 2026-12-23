#!/usr/bin/env python3
"""만든 동작 설명 페이지를 브라우저로 열어 검사한다. 실패가 있으면 종료 코드 1.

    python3 check.py page.html [--root 소스폴더] [--shot 폴더]

- 글자 13px 이상(흐름도는 1440px 화면에서 실제로 보이는 크기), 390 · 1440px 에서 가로 넘침 없음, 콘솔 오류 없음
- 필수 절: 결과 비교(.cmp) · 흐름도 · 단계 절([data-step]) · 결과 카드(.rc) · 한계(.lims)
- 단계 절마다 코드 근거(.evidence), 예시 카드마다 출처(h4 data-src), 넘겨 보기 칸마다 통과 · 실패 둘 다
- --root: 근거의 `파일:줄` 이 실제로 있는지. 내용이 맞는지는 사람이 본다
"""
import argparse
import re
import sys
from pathlib import Path

JS = r"""() => {
  const out = [], q = (s, r = document) => [...r.querySelectorAll(s)], name = e => e.dataset.nav || e.id || e.dataset.title || e.textContent.trim().slice(0, 24);
  for (const [s, t] of [['.cmp', '결과 비교(.cmp)'], ['.flow svg', '흐름도'], ['section[data-step]', '단계 절(data-step)'], ['.rc', '결과 카드(.rc)'], ['.lims', '한계(.lims)']]) if (!q(s).length) out.push(t + ' 없음');
  q('section[data-step]').forEach(s => { if (!s.querySelector('.evidence code')) out.push(`단계 '${name(s)}': 코드 근거(.evidence) 없음`); });
  q('.case').forEach(c => { if (!/^(실제|만든 예시)/.test(c.querySelector('h4')?.dataset.src || '')) out.push(`예시 '${c.textContent.trim().slice(0, 24)}': data-src 는 '실제 …' 또는 '만든 예시'`); });
  q('.walk > .step').forEach(s => { if (!s.querySelector('.pass') || !s.querySelector('.fail, .part')) out.push(`넘겨 보기 '${name(s)}': 통과 · 실패가 둘 다 있어야 함`); });
  q('a[href^="#"]').forEach(a => { const h = decodeURIComponent(a.getAttribute('href').slice(1)); if (!document.getElementById(h)) out.push(`링크 #${h} 의 자리 없음`); });
  q('.term').forEach(t => { if (!t.dataset.tip) out.push(`용어 '${t.textContent}': data-tip 없음`); });
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), small = new Set();
  while (w.nextNode()) { const p = w.currentNode.parentElement; if (!w.currentNode.data.trim() || p.closest('script,style')) continue;
    const svg = p.closest('svg'), k = svg ? svg.getBoundingClientRect().width / svg.viewBox.baseVal.width : 1, px = parseFloat(getComputedStyle(p).fontSize) * k;
    if (px < 12.95) small.add(`${px.toFixed(1)}px '${w.currentNode.data.trim().slice(0, 20)}'`); }
  small.forEach(s => out.push('작은 글자 ' + s));
  return out;
}"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page", type=Path)
    ap.add_argument("--root", type=Path)
    ap.add_argument("--shot", type=Path)
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright 가 없어 검사하지 못했다: pip install playwright && playwright install chromium")
    fails = []
    if a.root:
        for block in re.findall(r'<details class="evidence">(.*?)</details>', a.page.read_text(encoding="utf-8"), re.S):
            for f, s, e in re.findall(r"<code>([^<:]+):(\d+)(?:-(\d+))?</code>", block):
                p = a.root / f
                if not p.is_file():
                    fails.append(f"근거 파일 없음: {f}")
                elif int(e or s) > len(p.read_text(encoding="utf-8", errors="replace").splitlines()):
                    fails.append(f"근거 줄이 파일보다 김: {f}:{e or s}")
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, h, scheme in ((1440, 900, "light"), (390, 844, "light"), (1440, 900, "dark")):
            pg = b.new_page(viewport={"width": w, "height": h}, color_scheme=scheme)
            pg.on("console", lambda m: m.type == "error" and fails.append(f"콘솔: {m.text}"))
            pg.on("pageerror", lambda e: fails.append(f"스크립트 오류: {e}"))
            pg.goto(a.page.resolve().as_uri())
            if scheme == "light":
                if w == 1440:
                    fails += pg.evaluate(JS)
                over = pg.evaluate("""() => [...document.querySelectorAll('body *')].filter(e => !e.closest('.scroll,nav,svg,#tip') && e.getBoundingClientRect().right > innerWidth + 1).slice(0, 5).map(e => e.className || e.tagName)""")
                fails += [f"{w}px 에서 가로로 넘침: {o}" for o in over]
            if a.shot:
                a.shot.mkdir(parents=True, exist_ok=True)
                pg.screenshot(path=str(a.shot / f"{w}-{scheme}.png"), full_page=True)
            pg.close()
        b.close()
    for f in dict.fromkeys(fails):
        print("✗", f)
    print(f"실패 {len(set(fails))}")
    sys.exit(bool(fails))


if __name__ == "__main__":
    main()
