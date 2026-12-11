(() => {
  const d = document, root = d.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // page load choreography
  addEventListener('load', () => requestAnimationFrame(() => root.classList.add('loaded')));
  setTimeout(() => root.classList.add('loaded'), 1800);

  // shell path lengths
  d.querySelectorAll('.shell .outline').forEach(p => { try { p.style.setProperty('--len', Math.ceil(p.getTotalLength())); } catch (e) {} });

  // header
  const header = d.querySelector('.site-header');
  const onScroll = () => header && header.classList.toggle('scrolled', scrollY > 30);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // mobile menu
  const tog = d.querySelector('.menu-toggle');
  if (tog) {
    tog.addEventListener('click', () => {
      const open = root.classList.toggle('menu-open');
      tog.setAttribute('aria-expanded', open);
      d.body.style.overflow = open ? 'hidden' : '';
    });
    d.querySelectorAll('.nav-links a').forEach(a => a.addEventListener('click', () => {
      root.classList.remove('menu-open'); tog.setAttribute('aria-expanded', false); d.body.style.overflow = '';
    }));
  }

  // button ripple origin
  d.querySelectorAll('.btn').forEach(b => b.addEventListener('pointermove', e => {
    const r = b.getBoundingClientRect();
    b.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    b.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }));

  // reveal on scroll
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: .16, rootMargin: '0px 0px -40px 0px' });
  d.querySelectorAll('.rv, .process, [data-draw]').forEach(el => io.observe(el));

  // stagger siblings
  d.querySelectorAll('[data-stagger]').forEach(g => [...g.children].forEach((c, i) => { c.classList.add('rv'); c.style.setProperty('--d', (i * .09) + 's'); io.observe(c); }));

  // counters
  const fmt = (n, raw) => raw ? String(n) : n.toLocaleString('en-GB');
  const cio = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return; cio.unobserve(e.target);
    const el = e.target, to = +el.dataset.count, pre = el.dataset.pre || '', suf = el.dataset.suf || '';
    if (reduce) { el.textContent = pre + fmt(to, el.dataset.raw) + suf; return; }
    const t0 = performance.now(), dur = 1600;
    const tick = t => { const k = Math.min(1, (t - t0) / dur), v = Math.round(to * (1 - Math.pow(1 - k, 4))); el.textContent = pre + fmt(v, el.dataset.raw) + suf; if (k < 1) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  }), { threshold: .6 });
  d.querySelectorAll('[data-count]').forEach(el => cio.observe(el));

  // gentle parallax
  const par = [...d.querySelectorAll('[data-parallax]')];
  if (par.length && !reduce) {
    const run = () => {
      par.forEach(el => {
        const r = el.getBoundingClientRect(), s = +el.dataset.parallax || .1;
        if (r.bottom < -200 || r.top > innerHeight + 200) return;
        el.style.transform = `translate3d(0,${((r.top + r.height / 2) - innerHeight / 2) * -s}px,0)`;
      });
    };
    addEventListener('scroll', () => requestAnimationFrame(run), { passive: true }); run();
  }

  // hero pointer tilt
  const art = d.querySelector('.hero-art');
  if (art && !reduce && matchMedia('(pointer:fine)').matches) {
    const layers = art.querySelectorAll('[data-depth]');
    d.querySelector('.hero').addEventListener('pointermove', e => {
      const x = e.clientX / innerWidth - .5, y = e.clientY / innerHeight - .5;
      layers.forEach(l => { const k = +l.dataset.depth; l.style.translate = `${x * k}px ${y * k}px`; });
    });
  }

  // grant explorer
  const range = d.getElementById('grant');
  if (range) {
    const amt = d.getElementById('ex-amount'), box = d.getElementById('ex-swap');
    const bands = [
      { max: 499, tag: 'Small grant', h: 'A focused, practical boost', p: 'Smaller awards from £250 can make a real difference to a single piece of equipment, an outing or a short project. Get in touch first if you’re unsure whether your request fits.' },
      { max: 1000, tag: 'Fast track · about 8 weeks', h: 'Can be decided between meetings', p: 'Small grants of £500 to £1,000 can be processed outside the scheduled board meetings, with funds usually received within around eight weeks.' },
      { max: 10000, tag: 'Quarterly board decision', h: 'Considered at the next board meeting', p: 'Larger grants are considered at the quarterly meeting nearest to when you apply. Decisions usually follow within a month of that meeting, and funds are released shortly after approval.' }
    ];
    let last = -1;
    const update = () => {
      const v = +range.value, min = +range.min, max = +range.max;
      range.style.setProperty('--p', ((v - min) / (max - min) * 100) + '%');
      amt.textContent = '£' + fmt(v);
      const i = bands.findIndex(b => v <= b.max);
      if (i !== last) {
        last = i; box.classList.add('out');
        setTimeout(() => { const b = bands[i]; box.innerHTML = `<span class="tag">${b.tag}</span><h3>${b.h}</h3><p>${b.p}</p>`; box.classList.remove('out'); }, 220);
      }
    };
    range.addEventListener('input', update); update();
  }

  // process steps light up
  const steps = d.querySelectorAll('.step');
  if (steps.length) {
    const sio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { steps.forEach((s, i) => setTimeout(() => s.classList.add('lit'), 300 + i * 500)); sio.disconnect(); } }), { threshold: .5 });
    sio.observe(steps[0].parentElement);
  }

  // testimonials
  const tw = d.querySelector('.t-wrap');
  if (tw) {
    const cards = [...tw.querySelectorAll('.t-card')], dots = tw.querySelector('.t-dots');
    let i = 0, timer;
    cards.forEach((c, k) => { const b = d.createElement('button'); b.setAttribute('aria-label', 'Show testimonial ' + (k + 1)); b.innerHTML = '<i></i>'; b.onclick = () => go(k, true); dots.appendChild(b); });
    const btns = [...dots.children];
    const go = (k, user) => {
      i = (k + cards.length) % cards.length;
      cards.forEach((c, n) => { c.classList.toggle('on', n === i); c.setAttribute('aria-hidden', n !== i); });
      btns.forEach((b, n) => { b.classList.remove('on'); void b.offsetWidth; b.classList.toggle('on', n === i); });
      clearTimeout(timer); if (!reduce) timer = setTimeout(() => go(i + 1), 7000);
    };
    tw.querySelector('.prev').onclick = () => go(i - 1, true);
    tw.querySelector('.next').onclick = () => go(i + 1, true);
    tw.addEventListener('mouseenter', () => { tw.classList.add('paused'); clearTimeout(timer); });
    tw.addEventListener('mouseleave', () => { tw.classList.remove('paused'); go(i); });
    let sx = null;
    tw.addEventListener('touchstart', e => sx = e.touches[0].clientX, { passive: true });
    tw.addEventListener('touchend', e => { if (sx === null) return; const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 40) go(i + (dx < 0 ? 1 : -1), true); sx = null; });
    go(0);
  }

  // gallery lightbox
  const lb = d.querySelector('.lightbox');
  if (lb) {
    const items = [...d.querySelectorAll('.g-item')], img = lb.querySelector('img');
    const srcs = [...new Set(items.map(b => b.dataset.full))];
    let k = 0;
    const show = n => { k = (n + srcs.length) % srcs.length; img.src = srcs[k]; };
    const open = s => { show(srcs.indexOf(s)); lb.classList.add('on'); d.body.style.overflow = 'hidden'; lb.querySelector('.lb-close').focus(); };
    const close = () => { lb.classList.remove('on'); d.body.style.overflow = ''; };
    items.forEach(b => b.addEventListener('click', () => open(b.dataset.full)));
    lb.querySelector('.lb-close').onclick = close;
    lb.querySelector('.lb-prev').onclick = e => { e.stopPropagation(); show(k - 1); };
    lb.querySelector('.lb-next').onclick = e => { e.stopPropagation(); show(k + 1); };
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    addEventListener('keydown', e => { if (!lb.classList.contains('on')) return; if (e.key === 'Escape') close(); if (e.key === 'ArrowLeft') show(k - 1); if (e.key === 'ArrowRight') show(k + 1); });
  }

  // active nav link on scroll
  const links = [...d.querySelectorAll('.nav-links a[href^="#"]')];
  if (links.length) {
    const map = links.map(a => [a, d.querySelector(a.getAttribute('href'))]).filter(x => x[1]);
    const nio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) map.forEach(([a, s]) => a.classList.toggle('active', s === e.target)); }), { rootMargin: '-45% 0px -50% 0px' });
    map.forEach(([, s]) => nio.observe(s));
  }

  // application form → POST /api/apply (sent by the Worker through Postmark)
  const form = d.querySelector('form.apply');
  if (form) {
    const t0 = Date.now();
    const fields = [...form.querySelectorAll('.field input, .field textarea')], bar = form.querySelector('.progress i');
    const req = fields.filter(f => f.required), errBox = form.querySelector('.form-error'), btn = form.querySelector('.submit');
    const prog = () => bar.style.width = (req.filter(f => f.value.trim()).length / req.length * 100) + '%';
    const valid = f => f.value.trim() ? f.checkValidity() : !f.required;
    fields.forEach(f => {
      f.addEventListener('input', () => { f.closest('.field').classList.remove('bad'); prog(); });
      f.addEventListener('blur', () => { if (f.value.trim()) f.closest('.field').classList.toggle('bad', !valid(f)); });
      const c = f.parentElement.querySelector('.count');
      if (c) { const upd = () => c.textContent = f.value.length > 200 ? f.value.length.toLocaleString('en-GB') + ' characters' : ''; f.addEventListener('input', upd); }
    });
    form.querySelectorAll('.money input').forEach(i => i.addEventListener('blur', () => {
      const n = parseInt(i.value.replace(/[^\d]/g, ''), 10); i.value = n ? n.toLocaleString('en-GB') : '';
    }));
    form.addEventListener('submit', async e => {
      e.preventDefault();
      errBox.hidden = true;
      let bad = null;
      fields.forEach(f => { const ok = valid(f); f.closest('.field').classList.toggle('bad', !ok); if (!ok && !bad) bad = f; });
      if (bad) { bad.focus(); return; }
      const data = Object.fromEntries(new FormData(form)); data.elapsed = Date.now() - t0;
      btn.disabled = true; form.classList.add('sending');
      try {
        const r = await fetch('/api/apply', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) });
        const j = await r.json().catch(() => ({}));
        if (!r.ok || !j.ok) throw new Error(j.error || 'Sorry, your application could not be sent. Please try again, or email info@debritotrust.org.');
        form.querySelector('.form-body').hidden = true;
        const done = form.querySelector('.form-done');
        done.classList.add('on');
        done.querySelectorAll('.shell .outline').forEach(p => { try { p.style.setProperty('--len', Math.ceil(p.getTotalLength())); } catch (e) {} });
        requestAnimationFrame(() => requestAnimationFrame(() => done.classList.add('in')));
        form.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
      } catch (err) {
        errBox.textContent = err.message; errBox.hidden = false;
      } finally {
        btn.disabled = false; form.classList.remove('sending');
      }
    });
  }

  const y = d.getElementById('yr'); if (y) y.textContent = new Date().getFullYear();
})();
