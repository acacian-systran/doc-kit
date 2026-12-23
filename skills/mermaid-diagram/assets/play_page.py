#!/usr/bin/env python3
"""그림 재생 페이지 생성기 — flowchart 그림을 한 단계씩 따라가는 HTML 한 장.

    python3 play_page.py --fig d-X-step1.mmd --fig d-X-step2.mmd --sim sim.js \
        --data ddl=schema.sql --data run=run.json -o X-재생.html

--fig   그림 .mmd. 옆에 렌더된 .svg 가 있어야 한다(render.sh). 여럿이면 순서대로 탭이 된다.
        단계의 fig 는 이 파일 이름(확장자 뺀 것)이다. 첫 단계에 fig 가 없으면 첫 그림.
--sim   단계를 만드는 JS. 실제 데이터로 알고리즘을 돌려 play.step(...) 을 부른다(references/play.md).
--data  이름=파일. sim 안에서 play.data.이름 으로 읽는다. .json 은 객체, 그 밖은 글자 그대로.
        값을 sim 에 손으로 옮겨 적지 않으려고 둔 것이다.

만들기 전에 node 로 sim 을 돌려 단계를 검사한다 — 없는 상자 · 없는 선 · 제목 없는 단계는 오류,
근거(cite) 없는 단계 · 그림에 없는 길은 알린다. node 가 없으면 검사를 건너뛰고 그렇게 말한다.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_fig(mmd: Path, idx: int) -> dict:
    svg_path = mmd.with_suffix(".svg")
    if not svg_path.exists():
        sys.exit(f"! {svg_path} 없음 — 먼저 render.sh {mmd} 로 렌더한다")
    src = mmd.read_text(encoding="utf-8")
    svg = svg_path.read_text(encoding="utf-8")
    if not re.search(r"^\s*(flowchart|graph)\b", src, re.M):
        sys.exit(f"! {mmd.name}: flowchart 만 재생한다")
    m = re.search(r'<svg[^>]*\bid="([^"]+)"', svg)
    if not m:
        sys.exit(f"! {svg_path.name}: svg id 를 찾지 못함")
    old, new = m.group(1), f"plfig{idx}"
    # id 를 바꿀 때는 스타일 · marker 참조까지 한꺼번에 바꾼다 (id 만 바꾸면 그림 스타일이 모두 빠진다)
    svg = re.sub(rf"(?<![\w-]){re.escape(old)}(?![\w])", new, svg)
    svg = re.sub(r"<\?xml[^>]*\?>", "", svg).strip()
    nodes = sorted(set(re.findall(rf'id="{new}-flowchart-(.+?)-\d+"', svg)), key=len, reverse=True)
    edges = []
    for eid in dict.fromkeys(re.findall(r'data-id="(L_.+?_\d+)"', svg)):
        body = eid[2:eid.rfind("_")]
        hit = [(a, body[len(a) + 1:]) for a in nodes if body.startswith(a + "_") and body[len(a) + 1:] in nodes]
        if hit:
            edges.append({"id": eid, "from": hit[0][0], "to": hit[0][1]})
    title = re.search(r"^title:\s*(.+)$", src, re.M)
    q = re.search(r"^%%\s*답하는 질문:\s*(.+)$", src, re.M)
    return {"key": mmd.stem, "title": title.group(1).strip() if title else mmd.stem,
            "question": q.group(1).strip() if q else "", "nodes": sorted(nodes), "edges": edges, "svg": svg}


def check(cfg: dict, sim: str, core: str) -> bool:
    node = shutil.which("node")
    if not node:
        print("! node 없음 — 단계 검사를 건너뜀. 브라우저 콘솔의 [재생] 경고를 본다", file=sys.stderr)
        return True
    harness = core + r"""
const fs = require('fs');
const CFG = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const S = { meta: {}, state: null, steps: [] };
const play = { data: CFG.data, meta: m => Object.assign(S.meta, m), state: o => { S.state = o; }, step: s => { S.steps.push(s); }, _S: S };
eval(fs.readFileSync(process.argv[3], 'utf8'));
const R = plResolve(S.steps, CFG.figs, CFG.order[0]);
const gaps = R.steps.filter(s => s.gap);
const nocite = R.steps.filter(s => !s.cite).length;
console.log(JSON.stringify({ n: R.steps.length, errs: R.errs, title: S.meta.title || '', state: !!S.state,
  gaps: gaps.map(s => `${s.fig}: ${s.gap.from || '(그대로)'} → ${s.gap.to}${s.gapNote ? ' · ' + s.gapNote : ''}`),
  nocite, footer: (S.meta.footer || []).length }));
"""
    with tempfile.TemporaryDirectory() as td:
        hp, cp, sp = Path(td, "h.js"), Path(td, "cfg.json"), Path(td, "sim.js")
        hp.write_text(harness, encoding="utf-8")
        cp.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
        sp.write_text(sim, encoding="utf-8")
        r = subprocess.run([node, str(hp), str(cp), str(sp)], capture_output=True, text=True)
    if r.returncode:
        print("! sim 실행 오류\n" + r.stderr.strip(), file=sys.stderr)
        return False
    o = json.loads(r.stdout.strip().splitlines()[-1])
    for e in o["errs"]:
        print("! " + e, file=sys.stderr)
    if not o["n"]:
        print("! 단계 0개 — sim 이 play.step 을 부르지 않음", file=sys.stderr)
    if not o["title"]:
        print("! play.meta 에 title 없음", file=sys.stderr)
    if o["nocite"] == o["n"] and o["n"]:
        print("! 근거(cite)가 있는 단계가 하나도 없음", file=sys.stderr)
    if not o["footer"]:
        print("! play.meta.footer 없음 — 근거 파일 · 논문이 채우지 않아 일반 동작으로 채운 것을 적는다", file=sys.stderr)
    print(f"  단계 {o['n']}개 · 상태 칸 {'있음' if o['state'] else '없음'} · 근거 없는 단계 {o['nocite']}개 · 그림에 없는 길 {len(o['gaps'])}곳")
    for g in dict.fromkeys(o["gaps"]):
        print(f"    - {g}")
    return not o["errs"] and o["n"] > 0


def main():
    ap = argparse.ArgumentParser(description="그림 재생 페이지")
    ap.add_argument("--fig", action="append", required=True, type=Path, help="그림 .mmd (옆에 .svg)")
    ap.add_argument("--sim", required=True, type=Path, help="단계를 만드는 JS")
    ap.add_argument("--data", action="append", default=[], help="이름=파일")
    ap.add_argument("--title", default="", help="문서 제목(sim 의 play.meta.title 이 우선)")
    ap.add_argument("-o", "--out", type=Path, help="출력 HTML")
    ap.add_argument("--check", action="store_true", help="검사만 하고 만들지 않음")
    a = ap.parse_args()

    figs = [read_fig(p, k) for k, p in enumerate(a.fig)]
    data = {}
    for d in a.data:
        name, _, path = d.partition("=")
        p = Path(path)
        if not name or not p.exists():
            sys.exit(f"! --data {d}: 이름=파일 형식, 파일이 있어야 함")
        txt = p.read_text(encoding="utf-8")
        data[name] = json.loads(txt) if p.suffix == ".json" else txt
    cfg = {"order": [f["key"] for f in figs],
           "figs": {f["key"]: {k: f[k] for k in ("title", "question", "nodes", "edges")} for f in figs},
           "data": data}
    sim = a.sim.read_text(encoding="utf-8")
    core = (HERE / "play.core.js").read_text(encoding="utf-8")
    ok = check(cfg, sim, core)
    if a.check:
        sys.exit(0 if ok else 1)
    if not ok:
        sys.exit("! 검사 오류 — 고친 뒤 다시 만든다")
    if not a.out:
        sys.exit("! -o 출력 경로가 필요함")

    tpl = (HERE / "play.template.html").read_text(encoding="utf-8")
    js = json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")
    figs_html = "".join(f'<div data-fig="{f["key"]}"{"" if k == 0 else " hidden"}>{f["svg"]}</div>' for k, f in enumerate(figs))
    title = (a.title or figs[0]["title"]).replace("<", "")
    out = (tpl.replace("/*CFG*/", js, 1).replace("/*CORE*/", core, 1)
           .replace("/*SIM*/", sim.replace("</script", "<\\/script"), 1)
           .replace("<!--FIGS-->", figs_html, 1).replace("{{TITLE}}", title, 1))
    a.out.write_text(out, encoding="utf-8")
    print(f"→ {a.out}  (그림 {len(figs)}장)")


if __name__ == "__main__":
    main()
