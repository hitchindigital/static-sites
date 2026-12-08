/* J-Clean site script — no dependencies */
(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  /* Sticky header shadow */
  const hdr = $('.header');
  // Header height never changes (no layout shift), and on/off thresholds differ so it can't flicker at the boundary.
  let scrolled = false, ticking = false;
  const onScroll = () => {
    if (ticking || !hdr) return; ticking = true;
    requestAnimationFrame(() => {
      const y = window.scrollY;
      const next = scrolled ? y > 4 : y > 48;
      if (next !== scrolled) { scrolled = next; hdr.classList.toggle('scrolled', scrolled); }
      ticking = false;
    });
  };
  onScroll(); addEventListener('scroll', onScroll, { passive: true });

  /* Mobile drawer */
  const drawer = $('#drawer'), burger = $('.hdr-cta .burger');
  let lastFocus;
  const setDrawer = open => {
    if (!drawer) return;
    drawer.classList.toggle('open', open);
    drawer.setAttribute('aria-hidden', String(!open));
    burger && burger.setAttribute('aria-expanded', String(open));
    document.body.style.overflow = open ? 'hidden' : '';
    if (open) { lastFocus = document.activeElement; setTimeout(() => $('nav a', drawer).focus(), 50); }
    else if (lastFocus) lastFocus.focus();
  };
  burger && burger.addEventListener('click', () => setDrawer(true));
  $$('[data-close]', drawer || document).forEach(b => b.addEventListener('click', () => setDrawer(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape' && drawer && drawer.classList.contains('open')) setDrawer(false); });

  /* Reveal on scroll */
  const rv = $$('.rv');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(el => io.observe(el));
  } else rv.forEach(el => el.classList.add('in'));

  /* Before/after slider */
  $$('[data-ba]').forEach(ba => {
    const r = $('input', ba);
    const set = v => ba.style.setProperty('--pos', v + '%');
    r.addEventListener('input', () => set(r.value)); set(r.value);
  });

  /* Testimonial carousel arrows */
  $$('.t-slider').forEach(sl => {
    const tr = $('.t-track', sl);
    $$('.t-nav button', sl).forEach(b => b.addEventListener('click', () => {
      const card = $('.t-card', tr); const step = card ? card.getBoundingClientRect().width + 22 : 300;
      tr.scrollBy({ left: step * Number(b.dataset.dir), behavior: 'smooth' });
    }));
  });

  /* Gallery tabs + lightbox */
  const tabs = $$('[role=tab][data-album]');
  if (tabs.length) {
    const show = id => {
      tabs.forEach(t => t.setAttribute('aria-selected', String(t.dataset.album === id)));
      $$('.album').forEach(a => { a.hidden = a.id !== id; });
    };
    tabs.forEach(t => t.addEventListener('click', () => { show(t.dataset.album); history.replaceState(null, '', '#' + t.dataset.album); }));
    const h = location.hash.slice(1); if (h && $('#' + CSS.escape(h) + '.album')) show(h);

    const lb = $('.lb'), lbImg = $('img', lb), lbCap = $('p', lb), lbCount = $('.count', lb);
    let items = [], idx = 0, opener;
    const render = () => { const it = items[idx]; lbImg.src = it.dataset.full; lbImg.alt = it.dataset.cap; lbCap.textContent = it.dataset.cap; lbCount.textContent = `${idx + 1} of ${items.length}`; };
    const open = btn => { opener = btn; items = $$('.g-item', btn.closest('.album')); idx = items.indexOf(btn); render(); lb.classList.add('open'); document.body.style.overflow = 'hidden'; $('.x', lb).focus(); };
    const close = () => { lb.classList.remove('open'); document.body.style.overflow = ''; opener && opener.focus(); };
    const go = d => { idx = (idx + d + items.length) % items.length; render(); };
    $$('.g-item').forEach(b => b.addEventListener('click', () => open(b)));
    $('.x', lb).addEventListener('click', close);
    $('.prev', lb).addEventListener('click', () => go(-1));
    $('.next', lb).addEventListener('click', () => go(1));
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    addEventListener('keydown', e => {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') go(-1); else if (e.key === 'ArrowRight') go(1);
    });
    let x0 = null;
    lb.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', e => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) go(dx < 0 ? 1 : -1); x0 = null; });
  }

  /* Testimonials: search + show more */
  const tlist = $('#tlist');
  if (tlist) {
    const cards = $$('.t-card', tlist), q = $('#tsearch'), count = $('#tcount'), more = $('#tmore');
    const PAGE = 30; let limit = PAGE;
    const text = cards.map(c => c.textContent.toLowerCase());
    const apply = () => {
      const term = q.value.trim().toLowerCase();
      let shown = 0, matched = 0;
      cards.forEach((c, i) => {
        const hit = !term || text[i].includes(term);
        if (hit) matched++;
        const vis = hit && (term || shown < limit);
        if (vis) shown++;
        c.classList.toggle('hide', !vis);
      });
      count.textContent = term ? `${matched} matching testimonial${matched === 1 ? '' : 's'}` : `Showing ${shown} of ${cards.length}`;
      more.hidden = !!term || shown >= cards.length;
    };
    q.addEventListener('input', apply);
    more.addEventListener('click', () => { limit += PAGE * 2; apply(); });
    apply();
  }

  /* Enquiry form */
  const form = $('#qform');
  if (form) {
    const card = form.closest('.form-card'), msg = $('.form-msg', form), btn = $('button[type=submit]', form);
    const steps = $$('.steps li', card);
    const params = new URLSearchParams(location.search);
    const pre = params.get('service');
    if (pre) { const cb = $(`input[name=services][value="${CSS.escape(pre)}"]`, form); if (cb) cb.checked = true; }
    const started = Date.now();
    const valid = {
      name: v => v.trim().length > 1,
      phone: v => v.replace(/[^0-9]/g, '').length >= 10,
      email: v => /^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$/.test(v.trim()),
      town: v => v.trim().length > 1,
      message: v => v.trim().length > 4,
    };
    const check = el => { const f = valid[el.name]; if (!f) return true; const ok = f(el.value); el.closest('.field').classList.toggle('bad', !ok); el.setAttribute('aria-invalid', String(!ok)); return ok; };
    Object.keys(valid).forEach(n => { const el = form.elements[n]; el.addEventListener('blur', () => { if (el.value) check(el); }); el.addEventListener('input', () => { if (el.closest('.field').classList.contains('bad')) check(el); }); });
    const progress = () => {
      const s1 = ['name', 'phone', 'email', 'town'].every(n => valid[n](form.elements[n].value));
      const s2 = s1 && valid.message(form.elements.message.value);
      steps.forEach((li, i) => li.classList.toggle('on', i === 0 || (i === 1 && s1) || (i === 2 && s2)));
    };
    form.addEventListener('input', progress);
    form.addEventListener('submit', async e => {
      e.preventDefault();
      msg.className = 'form-msg'; msg.textContent = '';
      const bad = Object.keys(valid).map(n => form.elements[n]).filter(el => !check(el));
      if (bad.length) { bad[0].focus(); return; }
      const fd = new FormData(form);
      const data = Object.fromEntries([...fd.entries()].filter(([k]) => k !== 'services'));
      data.services = fd.getAll('services');
      data.elapsed = Date.now() - started;
      btn.disabled = true; btn.classList.add('sending'); $('.lbl-t', btn).textContent = 'Sending…';
      try {
        const r = await fetch('/api/enquiry', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) });
        const j = await r.json().catch(() => ({}));
        if (!r.ok || !j.ok) throw new Error(j.error || 'Sorry, your message could not be sent.');
        card.classList.add('done'); card.scrollIntoView({ behavior: 'smooth', block: 'start' });
        $('.success', card).focus && $('.success', card).setAttribute('tabindex', '-1');
        $('.success', card).focus();
      } catch (err) {
        msg.className = 'form-msg err';
        msg.innerHTML = '';
        msg.append(document.createTextNode((err.message || 'Sorry, your message could not be sent.') + ' Please try again, or call us on '));
        const a = document.createElement('a'); a.href = 'tel:+441462420639'; a.textContent = '01462 420639'; msg.append(a, document.createTextNode('.'));
      } finally {
        btn.disabled = false; btn.classList.remove('sending'); $('.lbl-t', btn).textContent = 'Send enquiry';
      }
    });
  }
})();
