#!/usr/bin/env python3
"""본문 조각(*.src.html) → 동작 설명 페이지(HTML 한 장).

    python3 build.py flow.src.html -o flow-설명.html

조각에는 <title>, <meta name="description">, <header>, <section> 만 쓴다. 이 스크립트가 하는 일:
- CSS · JS 를 인라인하고, section 의 id + data-nav 로 차례를 만든다.
- <script type="application/json" class="flow"> 를 가로 흐름도 SVG 로 바꾼다. 좌표는 col · row 로 계산한다.
흐름도의 선이 상자를 지나거나 라벨이 겹치면 만들지 않고 끝낸다(종료 코드 1).
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FS, SUB, PAD = 15, 13, 14          # 제목 글자 · 작은 글자 · 상자 안 여백
KIND = {"step": "var(--ink)", "ok": "var(--ok)", "part": "var(--part)", "fail": "var(--bad)"}


def width(s, fs):
    return sum(fs if ord(c) > 0x2E80 else fs * (0.33 if c in " .,:;|'ilI·" else 0.62) for c in s)


def hit(a, b, pad=0):
    return a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad


def flow_svg(spec):
    nodes, errs = {n["id"]: n for n in spec["nodes"]}, []
    if len(nodes) != len(spec["nodes"]):
        errs.append("상자 id 중복")
    cells = {}
    for n in nodes.values():
        n["lines"] = n["label"].split("\n")
        n["subs"] = n.get("sub", "").split("\n") if n.get("sub") else []
        n["items"] = n.get("items", [])
        n["kind"] = n.get("kind", "step")
        if n["kind"] not in (*KIND, "check"):
            errs.append(f"{n['id']}: kind 는 step · check · ok · part · fail")
        w = max([width(t, FS) * 1.04 for t in n["lines"]] + [width(t, SUB) for t in n["subs"]] + [width(t, SUB) + 20 for t in n["items"]])
        h = 22 * len(n["lines"]) + 19 * len(n["subs"]) + 34 * len(n["items"])
        n["w"], n["h"] = (w * 1.5 + 34, h * 1.7 + 30) if n["kind"] == "check" else (max(w + 2 * PAD, 104), h + 24)
        if (n["col"], n["row"]) in cells:
            errs.append(f"{n['id']} · {cells[n['col'], n['row']]}: 같은 칸")
        cells[n["col"], n["row"]] = n["id"]
    edges = [dict(zip(("from", "to", "label", "kind"), list(e) + [""] * (4 - len(e)))) for e in spec["edges"]]
    for e in edges:
        for k in ("from", "to"):
            if e[k] not in nodes:
                sys.exit(f"✗ 흐름도: 선의 상자 id 없음 — {e[k]}")

    # 칸 크기 → 좌표
    ncol, nrow = max(n["col"] for n in nodes.values()) + 1, max(n["row"] for n in nodes.values()) + 1
    cw = [max([n["w"] for n in nodes.values() if n["col"] == c], default=0) for c in range(ncol)]
    rh = [max([n["h"] for n in nodes.values() if n["row"] == r], default=0) for r in range(nrow)]
    gap = [40.0] * ncol
    for e in edges:
        a, b = nodes[e["from"]], nodes[e["to"]]
        if a["row"] == b["row"] and b["col"] == a["col"] + 1:
            gap[a["col"]] = max(gap[a["col"]], width(e["label"], SUB) + 24)
    cx, x = [], 2.0
    for c in range(ncol):
        cx.append(x + cw[c] / 2)
        x += cw[c] + gap[c]
    W = x - gap[ncol - 1] + 2
    cy, y = [], 2.0
    for r in range(nrow):
        cy.append(y + rh[r] / 2)
        y += rh[r] + 40
    H = y - 40 + 2
    for n in nodes.values():
        n["x"], n["y"] = cx[n["col"]], cy[n["row"]]
        n["box"] = (n["x"] - n["w"] / 2, n["y"] - n["h"] / 2, n["x"] + n["w"] / 2, n["y"] + n["h"] / 2)

    out, labels = [], []
    # 선: 같은 줄이면 옆으로, 같은 칸이면 위아래로, 둘 다 다르면 위(아래)로 나가 옆에서 들어간다
    for e in edges:
        a, b = nodes[e["from"]], nodes[e["to"]]
        name = f"{e['from']} → {e['to']}"
        if a["row"] == b["row"]:
            s = 1 if b["x"] > a["x"] else -1
            pts = [(a["x"] + s * a["w"] / 2, a["y"]), (b["x"] - s * (b["w"] / 2 + 3), b["y"])]
            lab = ((pts[0][0] + pts[1][0]) / 2, a["y"] - 8, "middle")
        elif a["col"] == b["col"]:
            s = 1 if b["y"] > a["y"] else -1
            pts = [(a["x"], a["y"] + s * a["h"] / 2), (b["x"], b["y"] - s * (b["h"] / 2 + 3))]
            lab = (a["x"] + 9, (pts[0][1] + pts[1][1]) / 2 + 5, "start")
        else:
            s, t = (1 if b["y"] > a["y"] else -1), (1 if b["x"] > a["x"] else -1)
            pts = [(a["x"], a["y"] + s * a["h"] / 2), (a["x"], b["y"]), (b["x"] - t * (b["w"] / 2 + 3), b["y"])]
            lab = (a["x"] + t * 10, b["y"] - 8, "start" if t > 0 else "end")
        for p, q in zip(pts, pts[1:]):
            seg = (min(p[0], q[0]) - 1, min(p[1], q[1]) - 1, max(p[0], q[0]) + 1, max(p[1], q[1]) + 1)
            errs += [f"선 {name} 이 상자 {n['id']} 를 지난다 — row 를 옮긴다" for n in nodes.values() if n not in (a, b) and hit(seg, n["box"])]
        color = KIND.get(b["kind"], "var(--ink)") if b["kind"] in ("part", "fail") else "var(--ink)"
        dash = ' stroke-dasharray="5 4"' if e["kind"] == "read" else ""
        out.append(f'<path d="M{" L".join(f"{p[0]:.1f} {p[1]:.1f}" for p in pts)}" fill="none" stroke="{color}" stroke-width="1.8"{dash} marker-end="url(#fa-{b["kind"] if b["kind"] in ("part", "fail") else "step"})"/>')
        if e["label"]:
            w = width(e["label"], SUB)
            x0 = lab[0] - {"middle": w / 2, "start": 0, "end": w}[lab[2]]
            box = (x0, lab[1] - 12, x0 + w, lab[1] + 3)
            errs += [f"라벨 '{e['label']}' 이 상자 {n['id']} 와 겹친다" for n in nodes.values() if hit(box, n["box"], 1)]
            errs += [f"라벨 '{e['label']}' · '{o[1]}' 겹침" for o in labels if hit(box, o[0], 1)]
            if box[2] > W or box[0] < 0:
                errs.append(f"라벨 '{e['label']}' 이 그림 밖으로 나간다")
            labels.append((box, e["label"]))
            fill = color if color != "var(--ink)" else "var(--mute)"
            out.append(f'<text x="{lab[0]:.1f}" y="{lab[1]:.1f}" text-anchor="{lab[2]}" font-size="{SUB}" fill="{fill}">{html.escape(e["label"])}</text>')

    for n in nodes.values():
        x0, y0, x1, y1 = n["box"]
        k = n["kind"]
        if k == "check":
            g = [f'<polygon points="{x0:.1f},{n["y"]:.1f} {n["x"]:.1f},{y0:.1f} {x1:.1f},{n["y"]:.1f} {n["x"]:.1f},{y1:.1f}" fill="var(--bg)" stroke="var(--ink)" stroke-width="1.8"/>']
        else:
            fill = {"ok": "var(--okbg)", "part": "var(--partbg)", "fail": "var(--badbg)"}.get(k, "var(--bg)")
            g = [f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{n["w"]:.1f}" height="{n["h"]:.1f}" rx="{8 if k == "step" else min(n["h"] / 2, 24):.1f}" fill="{fill}" stroke="{KIND[k]}" stroke-width="1.8"/>']
        th = 22 * len(n["lines"]) + 19 * len(n["subs"]) + 34 * len(n["items"])
        ty = n["y"] - th / 2
        for t in n["lines"]:
            g.append(f'<text x="{n["x"]:.1f}" y="{ty + 16:.1f}" text-anchor="middle" font-size="{FS}" font-weight="700" fill="{KIND.get(k, "var(--ink)")}">{html.escape(t)}</text>')
            ty += 22
        for t in n["subs"]:
            g.append(f'<text x="{n["x"]:.1f}" y="{ty + 13:.1f}" text-anchor="middle" font-size="{SUB}" fill="var(--mute)">{html.escape(t)}</text>')
            ty += 19
        for t in n["items"]:
            g.append(f'<rect x="{x0 + 10:.1f}" y="{ty + 5:.1f}" width="{n["w"] - 20:.1f}" height="27" rx="5" fill="none" stroke="var(--line)" style="stroke-width:1.2"/>')
            g.append(f'<text x="{n["x"]:.1f}" y="{ty + 23:.1f}" text-anchor="middle" font-size="{SUB}" fill="var(--ink)">{html.escape(t)}</text>')
            ty += 34
        body = "".join(g)
        out.append(f'<a href="{html.escape(n["href"])}">{body}</a>' if n.get("href") else f"<g>{body}</g>")

    steps = sum(n["kind"] in ("step", "check") for n in nodes.values())
    if steps > 7:
        errs.append(f"단계 상자 {steps}개 — 7개까지. 자세한 것은 아래 절로 옮긴다")
    if errs:
        sys.exit("\n".join(f"✗ 흐름도: {e}" for e in dict.fromkeys(errs)))
    marks = "".join(f'<marker id="fa-{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" fill="{KIND[k]}"/></marker>' for k in ("step", "part", "fail"))
    return (f'<div class="scroll"><svg viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" style="min-width:{min(W, 1160) * 0.93:.0f}px" role="img" '
            f'aria-label="{html.escape(spec["alt"])}"><defs>{marks}</defs>{"".join(out)}</svg></div>'), W


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("-o", "--out", type=Path, required=True)
    a = ap.parse_args()
    body = a.src.read_text(encoding="utf-8")

    def take(pat, what):
        nonlocal body
        m = re.search(pat, body, re.S)
        if not m:
            sys.exit(f"✗ {what} 없음")
        body = body.replace(m.group(0), "", 1)
        return m.group(1).strip()

    title = take(r"<title>(.*?)</title>", "<title>")
    desc = take(r'<meta name="description" content="([^"]*)">', '<meta name="description">')

    def flow(m):
        svg, w = flow_svg(json.loads(m.group(1)))
        if w > 1240:
            print(f"! 흐름도 폭 {w:.0f}px — 1240px 을 넘으면 글자가 13px 아래로 줄어든다. 단계를 합치거나 라벨을 줄인다", file=sys.stderr)
        return f'<div class="flow">{svg}</div>'

    body, n = re.subn(r'<script type="application/json" class="flow">(.*?)</script>', flow, body, flags=re.S)
    if n != 1:
        sys.exit(f"✗ 전체 흐름도는 하나여야 한다 (지금 {n}개)")
    navs = re.findall(r'<section id="([\w-]+)"[^>]*data-nav="([^"]+)"', body)
    nav = '<nav aria-label="차례">' + "".join(f'<a href="#{i}">{t}</a>' for i, t in navs) + "</nav>"
    if "</header>" not in body:
        sys.exit("✗ <header> 없음")
    body = body.replace("</header>", f"</header>\n{nav}\n<main>", 1) + "\n</main>"
    css, js = (HERE / "page.css").read_text(encoding="utf-8"), (HERE / "page.js").read_text(encoding="utf-8")
    a.out.write_text(f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="{desc}">
<meta name="generator" content="how-it-works · {a.src.name}">
<style>
{css}</style>
</head>
<body>
{body.strip()}
<script>
{js}</script>
</body>
</html>
""", encoding="utf-8")
    print(a.out)


if __name__ == "__main__":
    main()
