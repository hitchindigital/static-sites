(() => {
  const B = window.BROOKERS || {};
  document.documentElement.classList.add('js');
  const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  const SHORT = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

  // London "now"
  function londonNow(offsetDays = 0) {
    const d = new Date(Date.now() + offsetDays * 864e5);
    const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Europe/London', year: 'numeric', month: '2-digit', day: '2-digit',
      hour: '2-digit', minute: '2-digit', weekday: 'short', hour12: false
    }).formatToParts(d).map(x => [x.type, x.value]));
    return { iso: `${p.year}-${p.month}-${p.day}`, wd: SHORT.indexOf(p.weekday), mins: (+p.hour % 24) * 60 + +p.minute };
  }
  const toMins = t => +t.slice(0, 2) * 60 + +t.slice(3);
  const fmt = t => { let h = +t.slice(0, 2), m = t.slice(3); const ap = h >= 12 ? 'pm' : 'am'; h = h % 12 || 12; return h + (m !== '00' ? '.' + m : '') + ap; };
  function hoursFor(branch, day) {
    const f = (B.festive || {})[day.iso];
    if (f && branch in f) return f[branch];
    return (B.hours[branch] || {})[day.wd] || null;
  }

  function statusText(branch) {
    const now = londonNow();
    const today = hoursFor(branch, now);
    if (today && now.mins >= toMins(today[0]) && now.mins < toMins(today[1])) {
      const left = toMins(today[1]) - now.mins;
      return { open: true, label: 'Open now', sub: left <= 60 ? `closes soon (${fmt(today[1])})` : `until ${fmt(today[1])}` };
    }
    if (today && now.mins < toMins(today[0])) return { open: false, label: 'Closed', sub: `opens ${fmt(today[0])} today` };
    for (let i = 1; i < 21; i++) {
      const d = londonNow(i), h = hoursFor(branch, d);
      if (h) return { open: false, label: 'Closed', sub: `opens ${fmt(h[0])} ${i === 1 ? 'tomorrow' : (i < 7 ? DAYS[d.wd] : d.iso.slice(8).replace(/^0/, '') + ' ' + new Date(d.iso).toLocaleString('en-GB', { month: 'short' }))}` };
    }
    return { open: false, label: 'Closed', sub: '' };
  }
  function paintStatus() {
    document.querySelectorAll('[data-status]').forEach(el => {
      if (!B.hours) return;
      const s = statusText(el.dataset.status);
      el.classList.toggle('is-open', s.open); el.classList.toggle('is-closed', !s.open);
      el.innerHTML = `<i></i><b>${s.label}</b><span>· ${s.sub}</span>`;
    });
  }
  paintStatus(); setInterval(paintStatus, 60000);

  // highlight today's row in hours lists
  const wd = londonNow().wd;
  document.querySelectorAll('.hours li').forEach(li => {
    const label = (li.firstElementChild || {}).textContent || '';
    const found = DAYS.map((d, i) => label.includes(d) ? i : -1).filter(i => i > -1);
    if (!found.length) return;
    const lo = found[0], hi = found[found.length - 1];
    if (wd >= lo && wd <= (label.includes('–') ? hi : lo)) li.classList.add('is-today');
  });

  // festive notice
  const fn = document.querySelector('[data-festive]');
  if (fn && B.festiveUntil && londonNow().iso < B.festiveUntil) fn.hidden = false;

  // header + drawer
  const hdr = document.querySelector('[data-hdr]');
  const onScroll = () => hdr && hdr.classList.toggle('is-stuck', scrollY > 10);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  const burger = document.querySelector('[data-burger]'), drawer = document.querySelector('[data-drawer]');
  if (burger && drawer) {
    const set = open => {
      burger.setAttribute('aria-expanded', open); drawer.hidden = !open;
      document.body.style.overflow = open ? 'hidden' : '';
      burger.innerHTML = open
        ? '<svg class="i" viewBox="0 0 24 24"><path d="M18 6 6 18M6 6l12 12"/></svg><span class="sr">Close menu</span>'
        : '<svg class="i" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span class="sr">Menu</span>';
    };
    burger.addEventListener('click', () => set(drawer.hidden));
    addEventListener('keydown', e => { if (e.key === 'Escape' && !drawer.hidden) set(false); });
  }
  // keep the drawer below the header when the notice is showing
  const placeDrawer = () => { if (drawer && hdr) drawer.style.top = hdr.getBoundingClientRect().bottom + 'px'; };
  addEventListener('scroll', placeDrawer, { passive: true }); addEventListener('resize', placeDrawer);
  burger && burger.addEventListener('click', placeDrawer);

  // demo forms
  document.querySelectorAll('[data-demo-form]').forEach(f => f.addEventListener('submit', e => {
    e.preventDefault();
    f.classList.add('is-sent'); f.querySelector('.form__ok').hidden = false;
    f.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }));

  // news filters
  const grid = document.querySelector('[data-filter-grid]');
  document.querySelectorAll('[data-filter]').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('[data-filter]').forEach(x => x.classList.toggle('is-on', x === b));
    grid.querySelectorAll('[data-cat]').forEach(c => c.hidden = !(b.dataset.filter === '*' || c.dataset.cat === b.dataset.filter));
  }));

  // lightbox
  const lb = document.querySelector('[data-lightbox]');
  if (lb) {
    const close = () => { lb.hidden = true; document.body.style.overflow = ''; };
    document.querySelectorAll('[data-lb]').forEach(b => b.addEventListener('click', () => {
      lb.querySelector('img').src = b.dataset.lb; lb.querySelector('img').alt = b.dataset.cap;
      lb.querySelector('figcaption').textContent = b.dataset.cap;
      lb.hidden = false; document.body.style.overflow = 'hidden'; lb.querySelector('button').focus();
    }));
    lb.addEventListener('click', e => { if (e.target === lb || e.target.closest('[data-lb-close]')) close(); });
    addEventListener('keydown', e => { if (e.key === 'Escape' && !lb.hidden) close(); });
  }

  // reveal on scroll
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const els = document.querySelectorAll('.sec__head, .dcard, .chip, .bcard, .ncard, .award, .feats li, .tl__item, .range, .svcgrid article, .pcard');
    const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } }), { rootMargin: '0px 0px -8% 0px' });
    els.forEach((el, i) => { if (el.getBoundingClientRect().top > innerHeight) { el.setAttribute('data-reveal', ''); el.style.transitionDelay = (i % 4) * 60 + 'ms'; io.observe(el); } });
  }
  document.querySelectorAll('[data-year]').forEach(y => y.textContent = new Date().getFullYear());
})();
