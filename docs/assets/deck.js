/* Paper Memory 導讀簡報：翻頁、縮放、頁碼、引用 chip（hover 看原文、點擊跳到原文頁） */
(() => {
  const slides = [...document.querySelectorAll('.slide')];
  if (!slides.length) return;
  let i = Math.max(0, slides.findIndex(s => s.classList.contains('active')));

  // 引用 chip
  let sources = {};
  try { sources = JSON.parse(document.getElementById('sources')?.textContent || '{}'); } catch (e) { /* ignore */ }
  const tip = document.createElement('div');
  tip.className = 'cite-tip';
  document.body.appendChild(tip);


  // 頁碼（封面不顯示）
  slides.forEach((s, k) => {
    if (k && !s.querySelector('.pageno')) {
      const n = document.createElement('div');
      n.className = 'pageno';
      n.textContent = String(k + 1).padStart(2, '0');
      s.appendChild(n);
    }
  });

  // 導覽列
  const nav = document.createElement('div');
  nav.className = 'nav';
  nav.innerHTML = '<button class="prev" aria-label="上一頁">‹</button><div class="dots"></div>' +
    '<button class="next" aria-label="下一頁">›</button><button class="back" aria-label="回到引用處"></button>';
  document.body.appendChild(nav);
  const dots = nav.querySelector('.dots');
  const back = nav.querySelector('.back');
  nav.querySelector('.prev').onclick = () => go(-1);
  nav.querySelector('.next').onclick = () => go(1);
  slides.forEach((s, k) => {
    const d = document.createElement('div');
    d.className = 'pg';
    d.title = (k + 1) + ' · ' + (s.dataset.sec || '');
    d.onclick = () => set(k);
    dots.appendChild(d);
  });

  function set(n, keepBack) {
    i = (n + slides.length) % slides.length;
    slides.forEach((s, k) => s.classList.toggle('active', k === i));
    [...dots.children].forEach((d, k) => d.classList.toggle('on', k === i));
    history.replaceState(null, '', '#' + (i + 1));
    hideTip();
    if (!keepBack) back.classList.remove('on');
  }
  function go(d) { set(i + d); }
  back.onclick = () => set(+back.dataset.k);

  const h = parseInt(location.hash.slice(1), 10);
  set(h >= 1 && h <= slides.length ? h - 1 : i);

  addEventListener('keydown', e => {
    if (['ArrowRight', ' ', 'PageDown'].includes(e.key)) { e.preventDefault(); go(1); }
    if (['ArrowLeft', 'PageUp'].includes(e.key)) go(-1);
  });
  let tx = null;
  addEventListener('touchstart', e => { tx = e.touches[0].clientX; }, { passive: true });
  addEventListener('touchend', e => {
    if (tx === null) return;
    const dx = e.changedTouches[0].clientX - tx;
    if (Math.abs(dx) > 50) go(dx < 0 ? 1 : -1);
    tx = null;
  });

  const stage = document.getElementById('stage');
  function fit() {
    const W = document.documentElement.clientWidth || innerWidth;
    const H = document.documentElement.clientHeight || innerHeight;
    const s = Math.min(W * 0.96 / 1180, (H - 80) / 664);
    stage.style.transform = 'translate(-50%, -50%) scale(' + s + ')';
  }
  addEventListener('resize', fit);
  fit();

  function showTip(el) {
    const id = el.dataset.ref, s = sources[id];
    if (!s) return;
    tip.replaceChildren();
    const b = document.createElement('b');
    b.textContent = '📄 p.' + s.page + ' · ' + id;
    const t = document.createElement('div');
    t.textContent = '“' + s.text + '”';
    const sm = document.createElement('small');
    sm.textContent = '點一下跳到原文頁';
    tip.append(b, t, sm);
    tip.classList.add('on');
    const r = el.getBoundingClientRect(), w = tip.offsetWidth, hh = tip.offsetHeight;
    const x = Math.min(Math.max(8, r.left + r.width / 2 - w / 2), innerWidth - w - 8);
    let y = r.top - hh - 10;
    if (y < 8) y = r.bottom + 10;
    tip.style.left = x + 'px';
    tip.style.top = y + 'px';
  }
  function hideTip() { tip.classList.remove('on'); }

  document.addEventListener('mouseover', e => { const c = e.target.closest('.cite'); if (c) showTip(c); });
  document.addEventListener('mouseout', e => { if (e.target.closest('.cite')) hideTip(); });
  document.addEventListener('click', e => {
    const c = e.target.closest('.cite');
    if (!c) return;
    e.preventDefault();
    const id = c.dataset.ref;
    const q = document.querySelector('.slide[data-sec="quotes"] .qt[data-id="' + id + '"]') ||
              document.querySelector('.qt[data-id="' + id + '"]');
    if (!q) { showTip(c); return; }
    const k = slides.indexOf(q.closest('.slide'));
    if (k !== i) {
      back.dataset.k = i;
      back.textContent = '↩ 回第 ' + (i + 1) + ' 頁';
      set(k, true);
      back.classList.add('on');
    }
    document.querySelectorAll('.qt.hit').forEach(x => x.classList.remove('hit'));
    q.classList.add('hit');
    setTimeout(() => q.classList.remove('hit'), 2600);
  });
})();
