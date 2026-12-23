{
  // 넘겨 보기: .walk 안의 .step[data-title] 을 하나씩. 스크립트가 없으면 모두 펼쳐진 채로 남는다
  document.querySelectorAll('.walk').forEach(w => {
    const steps = [...w.querySelectorAll(':scope > .step')];
    const nav = document.createElement('div'); nav.className = 'walk-nav';
    nav.setAttribute('role', 'group'); nav.setAttribute('aria-label', w.dataset.label || '넘겨 보기');
    const btn = (t, f) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = f; nav.append(b); return b; };
    let cur = 0;
    const show = i => {
      cur = Math.max(0, Math.min(steps.length - 1, i));
      steps.forEach((s, k) => s.hidden = k !== cur);
      tabs.forEach((b, k) => k === cur ? b.setAttribute('aria-current', 'step') : b.removeAttribute('aria-current'));
      prev.disabled = cur === 0; next.disabled = cur === steps.length - 1;
    };
    const prev = btn('← 이전', () => show(cur - 1));
    const tabs = steps.map((s, k) => btn(`${k + 1} ${s.dataset.title}`, () => show(k)));
    const next = btn('다음 →', () => show(cur + 1));
    nav.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { show(cur + d); tabs[cur].focus(); e.preventDefault(); } });
    w.prepend(nav); show(0);
  });
  // 용어 설명
  let tip;
  const hide = () => { tip?.remove(); tip = null; };
  const open = e => {
    const t = e.target.closest?.('.term'); if (!t) return;
    hide(); tip = document.createElement('div'); tip.id = 'tip'; tip.role = 'tooltip'; tip.textContent = t.dataset.tip; document.body.append(tip);
    const r = t.getBoundingClientRect(), b = tip.getBoundingClientRect();
    tip.style.left = Math.max(12, Math.min(r.left, innerWidth - b.width - 12)) + 'px';
    tip.style.top = (r.top > b.height + 12 ? r.top - b.height - 8 : r.bottom + 8) + 'px';
  };
  document.querySelectorAll('.term').forEach(t => { t.tabIndex = 0; t.setAttribute('aria-description', t.dataset.tip); });
  document.addEventListener('mouseover', open); document.addEventListener('focusin', open);
  document.addEventListener('mouseout', hide); document.addEventListener('focusout', hide);
  document.addEventListener('keydown', e => e.key === 'Escape' && hide()); addEventListener('scroll', hide, true);
}
