// 재생 페이지 공용 — 단계 목록을 그림에 맞춰 푼다. play.template.html 과 play_page.py 의 검사가 함께 쓴다.
// figs: { key: { nodes: [id…], edges: [{ id, from, to }…] } }
// 돌려주는 것: { steps, errs } — steps 는 fig · edgeIds · gap 이 채워진 단계, errs 는 고칠 것.
function plResolve(raw, figs, firstKey) {
  const errs = [], out = [];
  raw.forEach((s, k) => {
    const n = k + 1, p = out[k - 1];
    const r = Object.assign({ lines: [], prose: [], pills: [], cite: '', short: '' }, s);
    r.fig = s.fig || (p ? p.fig : firstKey);
    r.figChanged = !!p && p.fig !== r.fig;
    const F = figs[r.fig];
    if (!F) { errs.push(`단계 ${n}: 없는 그림 fig="${r.fig}"`); r.edgeIds = []; r.gap = null; out.push(r); return; }
    if (!r.node || !F.nodes.includes(r.node)) errs.push(`단계 ${n}: ${r.fig} 에 없는 상자 node="${r.node}"`);
    if (!r.title) errs.push(`단계 ${n}: title 없음`);
    if (!r.short) r.short = r.title;
    const ids = new Set();
    let gap = null;
    // 앞 단계 상자 → 이 단계 상자. 같은 그림인데 선이 없으면 "그림에 없는 길"
    if (p && !r.figChanged && p.node !== r.node) {
      const hit = F.edges.filter(e => e.from === p.node && e.to === r.node);
      hit.forEach(e => ids.add(e.id));
      if (!hit.length && s.gap !== false) gap = { from: p.node, to: r.node };
    }
    // 더 켤 선: 'L_a_b_0' 또는 ['a', 'b']
    (s.edges || []).forEach(e => {
      const hit = Array.isArray(e) ? F.edges.filter(x => x.from === e[0] && x.to === e[1]) : F.edges.filter(x => x.id === e);
      if (!hit.length) errs.push(`단계 ${n}: ${r.fig} 에 없는 선 ${JSON.stringify(e)}`);
      hit.forEach(x => ids.add(x.id));
    });
    // gap: '글' — 상자는 그대로인데 그림이 이 경우를 그리지 않을 때 (예: child 가 없을 때)
    if (typeof s.gap === 'string' || s.gap === true) gap = gap || { from: null, to: r.node };
    r.gapNote = typeof s.gap === 'string' ? s.gap : '';
    r.edgeIds = [...ids];
    r.gap = gap;
    out.push(r);
  });
  return { steps: out, errs };
}
if (typeof module !== 'undefined') module.exports = { plResolve };
