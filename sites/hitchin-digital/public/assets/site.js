(function () {
  // Button fill-on-hover needs each label copied into data-label
  document.documentElement.classList.add('fx');
  var setLabel = function (b) { b.dataset.label = b.textContent.trim(); };
  document.querySelectorAll('.btn').forEach(setLabel);
  // Rows that fill on hover get a hover-coloured copy of their content laid on top
  document.querySelectorAll('.service-row, .award-list li, .mega-card').forEach(function (row) {
    var layer = document.createElement('div');
    layer.className = 'fill-layer'; layer.setAttribute('aria-hidden', 'true');
    layer.innerHTML = row.innerHTML;
    layer.querySelectorAll('[id]').forEach(function (el) { el.removeAttribute('id'); });
    row.appendChild(layer);
  });
  // Old one-page site links (hitchin.digital/#seo etc.) go to the new pages
  var old = {
    '#websites': '/websites/', '#google-ads': '/google-ads/', '#seo': '/seo/',
    '#email-campaigns': '/email-marketing/', '#contact': '/contact/', '#quote': '/contact/',
    '#cal': '/contact/#book', '#ethos': '/about/#ethos', '#charity': '/about/#charity',
    '#carbon': '/about/#carbon', '#awards': '/about/#awards', '#group': '/about/#group',
    '#thedcc': '/thedcc/'
  };
  if (location.pathname === '/' && old[location.hash]) { location.replace(old[location.hash]); return; }

  // Back to top: scroll the window itself (the sticky header can't be scrolled to)
  document.querySelectorAll('a[href="#top"]').forEach(function (a) {
    a.addEventListener('click', function (e) { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); history.replaceState(null, '', location.pathname + location.search); });
  });

  var header = document.querySelector('.site-header');
  var onScroll = function () { header.classList.toggle('scrolled', window.scrollY > 8); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  var toggle = document.querySelector('.menu-toggle'), nav = document.getElementById('site-nav');
  if (toggle) toggle.addEventListener('click', function () {
    var open = toggle.getAttribute('aria-expanded') !== 'true';
    toggle.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('open', open);
    document.body.style.overflow = open ? 'hidden' : '';
  });

  // Services mega menu: hover on desktop, click/tap everywhere, Escape or click outside closes
  var megaBtn = document.querySelector('.mega-toggle'), mega = document.getElementById('mega-services');
  if (megaBtn) {
    var li = megaBtn.parentNode, timer;
    var setMega = function (open) { megaBtn.setAttribute('aria-expanded', String(open)); mega.classList.toggle('open', open); };
    var desktop = function () { return window.matchMedia('(min-width: 981px) and (hover: hover)').matches; };
    megaBtn.addEventListener('click', function () {
      // With a mouse the menu is already open from hovering, so a click keeps it open rather than closing it
      if (desktop()) { clearTimeout(timer); setMega(true); return; }
      setMega(megaBtn.getAttribute('aria-expanded') !== 'true');
    });
    li.addEventListener('mouseenter', function () { if (desktop()) { clearTimeout(timer); setMega(true); } });
    li.addEventListener('mouseleave', function () { if (desktop()) { timer = setTimeout(function () { setMega(false); }, 180); } });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && megaBtn.getAttribute('aria-expanded') === 'true') { setMega(false); megaBtn.focus(); } });
    document.addEventListener('click', function (e) { if (desktop() && !li.contains(e.target)) setMega(false); });
    li.addEventListener('focusout', function (e) { if (desktop() && !li.contains(e.relatedTarget)) setMega(false); });
  }

  // FAQ: slide open and closed
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.faq details').forEach(function (d) {
    var sum = d.querySelector('summary'), body = d.querySelector('summary + div'), anim;
    if (d.open) d.classList.add('is-open');
    sum.addEventListener('click', function (e) {
      e.preventDefault();
      if (anim) anim.cancel();
      var opening = !d.open || !d.classList.contains('is-open');
      if (opening) { d.open = true; d.classList.add('is-open'); } else { d.classList.remove('is-open'); }
      if (reduce) { if (!opening) d.open = false; return; }
      var h = body.scrollHeight;
      anim = body.animate(
        opening ? [{ height: '0px', opacity: 0 }, { height: h + 'px', opacity: 1 }] : [{ height: h + 'px', opacity: 1 }, { height: '0px', opacity: 0 }],
        { duration: opening ? 340 : 260, easing: 'cubic-bezier(.2,.8,.2,1)' });
      anim.onfinish = function () { if (!opening) d.open = false; anim = null; };
    });
  });

  // Enquiry form: friendly inline checks, progress bar, then posts JSON to the Worker
  var form = document.getElementById('enquiry');
  if (form) {
    var card = document.getElementById('form-card');
    var status = form.querySelector('.form-status');
    var btn = form.querySelector('button[type=submit]');
    var label = btn.textContent;
    var bar = card.querySelector('.form-progress span');
    var required = [].slice.call(form.querySelectorAll('[required]'));
    var emailOk = function (v) { return /^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]{2,}$/.test(v); };
    var messages = {
      name: 'Please tell us your name.',
      email: 'Please add an email address so we can reply.',
      emailBad: 'That email address doesn’t look quite right. Please check it.',
      message: 'Please tell us a little about your project.'
    };
    var check = function (el, show) {
      var f = el.closest('.field'), v = el.value.trim(), msg = '';
      if (el.required && !v) msg = messages[el.name];
      else if (el.type === 'email' && v && !emailOk(v)) msg = messages.emailBad;
      var ok = !msg && !!v;
      f.classList.toggle('is-valid', ok);
      if (show || f.classList.contains('has-error')) {
        f.classList.toggle('has-error', !!msg);
        f.querySelector('.field-msg').textContent = msg;
        el.setAttribute('aria-invalid', msg ? 'true' : 'false');
      }
      return !msg;
    };
    var progress = function () {
      var done = required.filter(function (el) { return check(el, false); }).length;
      bar.style.width = (done / required.length * 100) + '%';
      card.classList.toggle('is-complete', done === required.length);
    };
    form.querySelectorAll('.control input, .control textarea').forEach(function (el) {
      el.addEventListener('input', function () { check(el, false); progress(); });
      el.addEventListener('blur', function () { if (el.value.trim() || el.dataset.touched) check(el, true); el.dataset.touched = '1'; progress(); });
    });
    // Message box grows with what's typed
    var ta = form.querySelector('textarea');
    var grow = function () { ta.style.height = 'auto'; ta.style.height = Math.max(150, ta.scrollHeight + 3) + 'px'; };
    ta.addEventListener('input', grow);
    progress();

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var firstBad = null;
      required.forEach(function (el) { if (!check(el, true) && !firstBad) firstBad = el; });
      progress();
      if (firstBad) { firstBad.focus(); return; }
      var fd = new FormData(form), data = {};
      fd.forEach(function (v, k) { data[k] = data[k] ? data[k] + ', ' + v : v; });
      btn.disabled = true; btn.textContent = 'Sending…'; setLabel(btn);
      status.textContent = ''; status.className = 'form-status';
      fetch('/api/contact', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, j: j }; }); })
        .then(function (res) {
          if (!res.ok || !res.j.ok) throw new Error(res.j.error || 'Your message could not be sent.');
          var done = document.getElementById('enquiry-done');
          done.querySelector('[data-name]').textContent = (data.name || '').trim().split(/\s+/)[0] || 'you';
          form.hidden = true; done.hidden = false; card.classList.add('is-done'); done.focus();
          card.scrollIntoView({ behavior: 'smooth', block: 'start' });
        })
        .catch(function (err) {
          status.className = 'form-status error';
          status.textContent = err.message + ' Please email ' + form.dataset.email + ' or call ' + form.dataset.phone + ' instead.';
          btn.disabled = false; btn.textContent = label; setLabel(btn);
        });
    });
  }
})();
