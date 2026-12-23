// FK-BFS 재생 — RIGOR 논문의 table 처리 순서를 eGov schema(table 8개)로 한 단계씩 돌린다.
// 값은 손으로 적지 않는다: table · FK 는 play.data.ddl(egov_mtg_ddl.sql)에서 읽고, 순서는 아래 BFS 가 정한다.
// 그림: d-FK-BFS-step1(① root table) → d-FK-BFS-step2(② child table enqueue 조건).
//
// 만들기:
//   python3 ../play_page.py --fig d-FK-BFS-step1.mmd --fig d-FK-BFS-step2.mmd \
//       --sim sim.js --data ddl=egov_mtg_ddl.sql -o FK-BFS-재생.html

// ---------- 데이터: DDL 에서 table · FK 읽기 ----------
const TABLES = [], FK = {};   // FK[child] = [[열 a, parent r′, 열 a′], …]
{
  let cur = null;
  for (const line of play.data.ddl.split('\n')) {
    let m = line.match(/^CREATE TABLE (\w+)/);
    if (m) { cur = m[1]; TABLES.push(cur); continue; }
    m = line.match(/FOREIGN KEY \w+ \(([^)]+)\) REFERENCES (\w+)\(([^)]+)\)/);
    if (m && cur) (FK[cur] = FK[cur] || []).push([m[1].replace(/,/g, ', '), m[2], m[3].replace(/,/g, ', ')]);
  }
  TABLES.sort();
}
const N = TABLES.length, NFK = Object.values(FK).reduce((n, x) => n + x.length, 0);
const parents = r => [...new Set((FK[r] || []).map(x => x[1]))].sort();
const children = p => TABLES.filter(c => parents(c).includes(p));
const triple = (c, p) => FK[c].filter(x => x[1] === p).map(x => `FK triple (${x[0]}, ${x[1]}, ${x[2]})`);
const sh = r => r.replace(/^COMTN/, '');

play.meta({
  title: `FK-BFS 재생 · eGov table ${N}개`,
  lead: `d-FK-BFS 의 ① · ② 그림을 실제 eGov schema(table ${N}개 · FK ${NFK}개)로 한 단계씩 돌린다. 오른쪽 그림은 렌더한 .mmd 그대로이고, 붉은 점선은 재생이 그림의 선 밖으로 간 곳이다.`,
  terms: [
    ['rt', '방금 queue 앞에서 꺼내 처리한 table. 처리 순서 ⟨r1, …, rT⟩의 t번째 칸.'],
    ['r', '지금 enqueue 여부를 판단하는 child table. rt를 참조하는 table 중 하나.'],
    ['r′', 'r의 FK가 가리키는 parent table. FK triple (a, r′, a′)의 가운데 값.'],
    ['frontier', '처리할 차례를 기다리는 table 줄. 앞에서 꺼내고 뒤에 넣음. 이 페이지에서는 queue와 같은 것.'],
    ['enqueue', 'table을 queue 뒤에 넣음. child table은 참조하는 parent가 모두 처리됐을 때만 넣음 (p.6).'],
    ['T', `전체 table 수. eGov 실험 schema는 ${N}.`],
  ],
  footer: [
    '근거: RIGOR 논문 p.5 (root table · 알파벳순) · p.6 (FK-Guided Traversal) · p.9 (T까지 반복) · p.22 (⟨r1, …, rT⟩). schema: data/egov_mtg/egov_mtg_ddl.sql 의 FOREIGN KEY.',
    '일반 동작으로 채운 것: queue 앞에서 꺼내는 동작, 보류한 table 을 다른 parent 처리 뒤 다시 판단하는 동작. 논문 문장은 enqueue 조건과 tie 규칙만 적음.',
  ],
});

// ---------- 상태 칸: FK 그래프 + queue · 처리됨 ----------
// 배치는 깊이(가장 먼 root 까지 FK 수)로 줄을 나누고, 줄 안에서는 parent 위치 평균 순 — 손 좌표 없음
const depth = {};
const dep = r => depth[r] ?? (depth[r] = parents(r).length ? 1 + Math.max(...parents(r).map(dep)) : 0);
TABLES.forEach(dep);
const rows = [];
TABLES.forEach(r => (rows[depth[r]] = rows[depth[r]] || []).push(r));
const POS = {}, GW = 640, ROWH = 120;
rows.forEach((row, d) => {
  if (d) row.sort((a, b) => avgX(a) - avgX(b));
  row.forEach((r, k) => { POS[r] = { x: (GW / row.length) * (k + 0.5), y: 46 + d * ROWH, label: r }; });
});
function avgX(r) { const ps = parents(r); return ps.reduce((s, p) => s + POS[p].x, 0) / ps.length; }

play.state({
  title: 'schema S · FK 그래프 (화살표 = child → parent)',
  init(host, ui) {
    const graph = ui.graph(host, { w: GW, h: 46 + (rows.length - 1) * ROWH + 40, nodes: POS, label: `eGov table ${N}개와 FK ${NFK}개`,
      edges: Object.entries(FK).flatMap(([c, xs]) => xs.map(x => ({ from: c, to: x[1], label: x[0] }))) });
    ui.legend(host, [['', '아직'], ['mark', 'root table'], ['wait', 'queue 안'], ['cur', 'rt 방금 꺼냄'], ['look', 'r 판단 중'], ['hold', '보류'], ['done', '처리됨']]);
    const q = ui.chips(host, { label: 'queue · frontier', right: '앞 → 뒤' });
    const d = ui.chips(host, { label: '처리됨 = 출력 순서 ⟨r1, …, rt⟩', dark: true });
    return (s, prev) => {
      const v = s.snap, marks = {};
      TABLES.forEach(r => {
        const m = { cls: [], sub: '' };
        const di = v.done.indexOf(r), qi = v.queue.indexOf(r);
        if (v.roots.includes(r)) { m.cls.push('mark'); m.sub = 'FK(r) = ∅ · root'; }
        if (di >= 0) { m.cls.push('done'); m.sub = `처리됨 · r${di + 1}`; }
        if (qi >= 0) { m.cls.push('wait'); m.sub = `queue ${qi + 1}번째`; }
        if (v.held.includes(r) && r !== v.judge) { m.cls.push('hold'); m.sub = '보류'; }
        if (r === v.cur) { m.cls.push('cur'); m.badge = 'rt'; m.sub = `rt · r${di + 1}`; }
        if (r === v.judge) { m.cls.push('look'); m.badge = 'r'; m.sub = s.node === 'enq' ? 'enqueue' : s.node === 'wait' ? '보류' : '판단 중'; }
        marks[r] = { cls: m.cls.join(' '), sub: m.sub, badge: m.badge };
      });
      graph.set(marks, v.judge ? (s.node === 'c' ? [[v.judge, v.cur]] : s.node === 'q1' ? parents(v.judge).map(p => [v.judge, p]) : []) : []);
      q.set(v.queue, prev && prev.snap.queue);
      d.set(v.done.map((r, k) => ({ text: r, tag: 'r' + (k + 1) })), prev && prev.snap.done.map((r, k) => ({ text: r, tag: 'r' + (k + 1) })), `t = ${v.done.length} / T = ${N}`);
    };
  },
});

// ---------- 시뮬레이션 ----------
let queue = [], done = [], held = [], roots = [];
const step = (s, extra = {}) => play.step(Object.assign(s, { snap: Object.assign({ queue: [...queue], done: [...done], held: [...held], roots: [...roots], cur: null, judge: null }, extra) }));
const pills = (cur, judge) => [
  cur ? { k: 'rt', v: `${cur} (방금 처리, t = ${done.length})`, kind: 'cur' } : { k: 'rt', v: '없음', kind: 'none' },
  judge ? { k: 'r', v: `${judge} (판단 중)`, kind: 'look' } : { k: 'r', v: '없음', kind: 'none' },
];

// ① root table — d-FK-BFS-step1
step({ fig: 'd-FK-BFS-step1', node: 'table_r', title: `schema S 읽기 → table ${N}개`,
  lines: [`T = ${N}`, `FOREIGN KEY ${NFK}개 → table마다 FK(r)`], short: 'schema S 읽기' });
const rootList = TABLES.filter(r => !FK[r]);
step({ node: 'q1', title: 'table마다 FK(r) = ∅ ?', edges: [['fk', 'q1']],
  lines: TABLES.map(r => FK[r] ? `✗ ${r} · FK ${FK[r].length}개` : `✓ ${r} · FK(r) = ∅`), cite: 'p.5', short: 'FK(r) = ∅ ? 판단' });
step({ node: 'child', title: `아니오 → child table ${N - rootList.length}개 · ② 에서 판단`,
  lines: TABLES.filter(r => FK[r]), short: `child table ${N - rootList.length}개` });
roots = rootList;
step({ node: 'root', gap: false, edges: [['q1', 'root']], title: `예 → root table ${roots.length}개`,
  lines: roots.map(r => `${r} · FK(r) = ∅`), prose: ['마름모의 두 갈래를 차례로 보임 — child 에서 root 로 가는 선이 그림에 없는 것은 정상'],
  cite: 'p.5 "tables with no foreign-key dependencies"', short: `root table ${roots.length}개` });
step({ node: 'q2', title: `root table 여럿? → ${roots.length > 1 ? '예' : '아니오'} (${roots.length}개)`, short: 'root table 여럿?' });
step({ node: 'abc', title: 'root table 끼리 알파벳순', lines: roots.map((r, k) => `${k + 1}. ${r}`),
  prose: ['root table 끼리는 서로 의존 없음 → 순서가 결과에 영향 없음'], cite: 'p.5 "processed in alphabetical order"', short: '알파벳순' });
queue = [...roots];
step({ node: 'front', title: '첫 frontier', lines: [`queue = ${queue.join(' → ')}`], cite: 'p.6 "Root tables … form the initial frontier"', short: '첫 frontier' });

// ② child table — d-FK-BFS-step2
step({ fig: 'd-FK-BFS-step2', node: 'q_prev', title: 'queue · frontier 에서 시작', lines: [`queue = ${queue.join(' → ')}`], short: '② queue 에서 시작' });
let t = 0;
while (queue.length) {
  const rt = queue.shift(); done.push(rt); t++;
  const ch = children(rt);
  step({ node: 't', edges: [['t', 'done']], pills: pills(rt), title: `t = ${t} · queue 앞에서 꺼냄 → r${t} = ${rt}`,
    lines: [`처리됨 ⟨…, r${t}⟩ 에 추가`, ch.length ? `${rt} 를 참조하는 child table ${ch.length}개` : `${rt} 를 참조하는 child table 없음`],
    cite: 'p.9 · Algorithm 1 줄 3', short: `t=${t} 꺼냄 · r${t} = ${sh(rt)}` }, { cur: rt });
  let last = 't';
  ch.forEach((c, k) => {
    const again = held.includes(c);
    step({ node: 'c', edges: [['schema_S', 'c']], pills: pills(rt, c), title: `child table r = ${c}`,
      gap: k ? '같은 rt 의 다음 child — 그림에는 child 를 하나씩 도는 반복이 없음' : undefined,
      lines: triple(c, rt), prose: again ? ['앞에서 보류했던 table → 다른 parent 가 방금 처리돼서 다시 판단'] : [],
      short: `r = ${sh(c)}${again ? ' (다시)' : ''}` }, { cur: rt, judge: c });
    const st = parents(c).map(p => [p, done.includes(p)]);
    const ok = st.every(x => x[1]);
    step({ node: 'q1', edges: [['done', 'q1']], pills: pills(rt, c), title: `${c} 가 참조하는 parent r′ 모두 처리됨?`,
      lines: st.map(([p, d]) => `${d ? '✓' : '✗'} ${p}${d ? ' 처리됨' : ' 아직'}`),
      cite: 'p.6 "child tables are enqueued once all referenced parents have been processed"',
      short: `parent 모두 처리됨? → ${ok ? '예' : '아니오'}` }, { cur: rt, judge: c });
    if (ok) {
      held = held.filter(x => x !== c); queue.push(c);
      step({ node: 'enq', edges: [['enq', 'q']], pills: pills(rt, c), title: `예 → enqueue ${c}`,
        lines: [`queue = ${queue.join(' → ')}`], prose: ['queue 뒤에 넣음 · 처리는 나중에 queue 앞에 왔을 때'],
        short: `enqueue ${sh(c)}` }, { cur: rt, judge: c });
      last = 'enq';
    } else {
      held.push(c);
      step({ node: 'wait', pills: pills(rt, c), title: `아니오 → 보류 ${c}`,
        lines: [`남은 parent: ${st.filter(x => !x[1]).map(x => x[0]).join(', ')}`],
        prose: ['queue에 넣지 않음 → 남은 parent가 처리될 때 그 parent의 child로 다시 판단'],
        short: `보류 ${sh(c)}` }, { cur: rt, judge: c });
      last = 'wait';
    }
  });
  const fin = done.length === N;
  step({ node: 'q2', edges: [['done', 'q2']], pills: pills(rt),
    gap: last === 't' ? 'child table 이 없을 때 = T? 로 가는 길' : last === 'wait' ? '보류에서 = T? 로 가는 길' : undefined,
    title: `처리한 table 수 = ${done.length} · T = ${N} → ${fin ? '예' : '아니오'}`,
    lines: [fin ? '모든 table 처리 → 끝' : `아직 ${N - done.length}개 남음 → 다음 table`],
    cite: fin ? 'p.9 "until all T = |R| tables have been processed"' : '', short: `= T? ${done.length}/${N} → ${fin ? '예' : '아니오'}` }, { cur: rt });
}
step({ node: 'out', title: `출력 ⟨r1, …, r${N}⟩ → RIGOR pipeline`, lines: done.map((r, k) => `r${k + 1} = ${r}`),
  prose: ['pipeline 이 이 순서대로 table 을 하나씩 처리 (r ← rt, t = 1 … T)'], cite: 'p.22 · Algorithm 1 줄 2–3', short: `출력 ⟨r1, …, r${N}⟩` });
