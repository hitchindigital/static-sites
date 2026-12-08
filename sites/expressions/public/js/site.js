/* Expressions Photography — site behaviour. No frameworks. */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.remove('no-js');

  /* header state + mobile menu */
  const hdr = $('.hdr');
  const onScroll = () => hdr && hdr.classList.toggle('scrolled', scrollY > 30);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  const btn = $('.menu-btn');
  if (btn) {
    const set = open => { document.body.classList.toggle('menu-open', open); btn.setAttribute('aria-expanded', String(open)); document.body.style.overflow = open ? 'hidden' : ''; };
    btn.addEventListener('click', () => set(!document.body.classList.contains('menu-open')));
    $$('.nav a').forEach(a => a.addEventListener('click', () => set(false)));
    addEventListener('keydown', e => { if (e.key === 'Escape') set(false); });
  }

  /* reveal on scroll */
  if ('IntersectionObserver' in window && !reduce) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
    $$('.rv').forEach(el => io.observe(el));
  } else $$('.rv').forEach(el => el.classList.add('in'));

  /* image fade-in once loaded */
  $$('.g img').forEach(img => { if (!img.complete) { img.classList.add('ld'); img.addEventListener('load', () => img.classList.remove('ld'), { once: true }); } });

  /* home hero slideshow */
  const slides = $$('.slide');
  if (slides.length > 1) {
    const cap = $('.hero-cap .c'), dots = $$('.dots button');
    let i = 0, t;
    const show = n => {
      const s = slides[n];
      const img = $('img', s);
      if (img.dataset.src) { img.src = img.dataset.src; img.removeAttribute('data-src'); }
      slides[i].classList.remove('on'); dots[i] && dots[i].classList.remove('on');
      i = n; s.classList.add('on'); dots[i] && dots[i].classList.add('on');
      if (cap) cap.innerHTML = s.dataset.cap;
      // warm the next one
      const nx = $('img', slides[(i + 1) % slides.length]);
      if (nx.dataset.src) { const p = new Image(); p.src = nx.dataset.src; }
    };
    const go = () => { clearTimeout(t); if (!reduce) t = setTimeout(() => { show((i + 1) % slides.length); go(); }, 6500); };
    dots.forEach((d, n) => d.addEventListener('click', () => { show(n); go(); }));
    document.addEventListener('visibilitychange', () => document.hidden ? clearTimeout(t) : go());
    show(0); go();
  }

  /* gallery filters (Travels by country) */
  const filters = $('.filters');
  if (filters) {
    const items = $$('.gallery .g'), count = $('.count b');
    filters.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      $$('button', filters).forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      const f = b.dataset.f; let n = 0;
      items.forEach(el => { const on = !f || el.dataset.tag === f; el.hidden = !on; if (on) n++; });
      if (count) count.textContent = n;
    });
  }

  /* lightbox: any [data-lb] link inside a [data-lb-group] container */
  const groups = $$('[data-lb-group]');
  if (groups.length) {
    const lb = document.createElement('div');
    lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Photograph viewer');
    const ic = d => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
    lb.innerHTML = `<div class="lb-top"><span class="lb-count"></span><button class="lb-close" aria-label="Close">${ic('<path d="M5 5l14 14M19 5 5 19"/>')}</button></div>
      <div class="lb-stage"><button class="lb-prev" aria-label="Previous photograph">${ic('<path d="m15 5-7 7 7 7"/>')}</button><img alt=""><button class="lb-next" aria-label="Next photograph">${ic('<path d="m9 5 7 7-7 7"/>')}</button></div>
      <div class="lb-bot"><div class="lb-cap"></div></div>`;
    document.body.appendChild(lb);
    const img = $('img', lb), capEl = $('.lb-cap', lb), cnt = $('.lb-count', lb);
    let list = [], idx = 0, last = null;
    const visible = g => $$('[data-lb]', g).filter(a => !a.hidden);
    const render = () => {
      const a = list[idx];
      img.classList.add('fade');
      const n = new Image();
      n.onload = () => { img.src = n.src; img.alt = a.dataset.title || ''; img.classList.remove('fade'); };
      n.src = a.dataset.lb;
      capEl.innerHTML = (a.dataset.title ? `${a.dataset.title}` : '') + (a.dataset.sub ? `<small>${a.dataset.sub}</small>` : '');
      cnt.textContent = `${idx + 1} / ${list.length}`;
      [1, -1].forEach(d => { const p = list[(idx + d + list.length) % list.length]; if (p) new Image().src = p.dataset.lb; });
      if (a.id) history.replaceState(null, '', '#' + a.id);
    };
    const open = (a) => {
      const g = a.closest('[data-lb-group]'); list = visible(g); idx = list.indexOf(a); last = a;
      render(); lb.classList.add('open'); document.body.style.overflow = 'hidden'; $('.lb-close', lb).focus();
    };
    const close = () => {
      lb.classList.remove('open'); document.body.style.overflow = '';
      history.replaceState(null, '', location.pathname + location.search);
      last && last.focus({ preventScroll: true });
    };
    const step = d => { idx = (idx + d + list.length) % list.length; render(); };
    groups.forEach(g => g.addEventListener('click', e => {
      const a = e.target.closest('[data-lb]'); if (!a || e.metaKey || e.ctrlKey) return;
      e.preventDefault(); open(a);
    }));
    $('.lb-close', lb).onclick = close; $('.lb-prev', lb).onclick = () => step(-1); $('.lb-next', lb).onclick = () => step(1);
    $('.lb-stage', lb).addEventListener('click', e => { if (e.target.classList.contains('lb-stage')) close(); });
    addEventListener('keydown', e => {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close(); else if (e.key === 'ArrowRight') step(1); else if (e.key === 'ArrowLeft') step(-1);
      else if (e.key === 'Tab') { const f = $$('button', lb); const i = f.indexOf(document.activeElement); e.preventDefault(); f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus(); }
    });
    let x0 = null;
    lb.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', e => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 45) step(dx < 0 ? 1 : -1); x0 = null; });
    // deep link: /travels/#india-kolkata-egg-porter opens that photograph
    if (location.hash.length > 1) { const a = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (a && a.matches('[data-lb]')) open(a); }
  }

  /* Instagram feed: swap the fallback tiles for his latest posts when the Worker has a token */
  const ig = $('[data-ig]');
  if (ig) {
    fetch('/api/instagram').then(r => r.ok ? r.json() : null).then(d => {
      const posts = d && Array.isArray(d.posts) ? d.posts.slice(0, 6) : [];
      if (posts.length < 6) return;
      const esc = s => String(s || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
      ig.innerHTML = posts.map(p => `<a href="${esc(p.permalink)}" rel="noopener" target="_blank"><img src="${esc(p.image)}" alt="${esc((p.caption || 'Instagram post').slice(0, 120))}" loading="lazy" decoding="async"></a>`).join('');
    }).catch(() => {});
  }

  /* contact form */
  const form = $('#cform');
  if (form) {
    const card = form.closest('.form'), msg = $('.form-msg', form), sb = $('button[type=submit]', form), started = Date.now();
    const valid = {
      name: v => v.trim().length > 1,
      email: v => /^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$/.test(v.trim()),
      message: v => v.trim().length > 4,
    };
    const check = el => { const ok = valid[el.name](el.value); el.closest('.field').classList.toggle('bad', !ok); el.setAttribute('aria-invalid', String(!ok)); return ok; };
    Object.keys(valid).forEach(n => { const el = form.elements[n]; el.addEventListener('blur', () => el.value && check(el)); el.addEventListener('input', () => el.closest('.field').classList.contains('bad') && check(el)); });
    const pre = new URLSearchParams(location.search).get('photo');
    if (pre && form.elements.message && !form.elements.message.value) form.elements.message.value = `I'd like to ask about the photograph "${pre.slice(0, 120)}".\n\n`;
    form.addEventListener('submit', async e => {
      e.preventDefault(); msg.textContent = '';
      const bad = Object.keys(valid).map(n => form.elements[n]).filter(el => !check(el));
      if (bad.length) { bad[0].focus(); return; }
      const data = Object.fromEntries(new FormData(form)); data.elapsed = Date.now() - started;
      sb.disabled = true; const label = sb.firstChild.textContent; sb.firstChild.textContent = 'Sending… ';
      try {
        const r = await fetch('/api/enquiry', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) });
        const j = await r.json().catch(() => ({}));
        if (!r.ok || !j.ok) throw new Error(j.error || 'Sorry, your message could not be sent.');
        card.classList.add('done'); const d = $('.done-msg', card); d.setAttribute('tabindex', '-1'); d.focus();
      } catch (err) { msg.textContent = err.message; sb.disabled = false; sb.firstChild.textContent = label; }
    });
  }
})();
