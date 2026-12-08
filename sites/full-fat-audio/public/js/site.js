/* Full Fat Audio — small progressive enhancements. No dependencies. */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* mobile menu */
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false'); toggle.focus(); }
    });
  }

  /* hero crossfade: one slow, quiet loop; pauses when the tab is hidden or the visitor prefers less motion */
  var slides = document.querySelectorAll('.screen .slide');
  if (slides.length > 1 && !reduce) {
    var i = 0, timer;
    var load = function (s) { var im = s.querySelector('img'); if (im && im.loading === 'lazy') im.loading = 'eager'; };
    load(slides[1]);
    var next = function () {
      slides[i].classList.remove('is-on');
      i = (i + 1) % slides.length;
      slides[i].classList.add('is-on');
      load(slides[(i + 1) % slides.length]);
    };
    var start = function () { stop(); timer = setInterval(next, 6000); };
    var stop = function () { if (timer) clearInterval(timer); };
    document.addEventListener('visibilitychange', function () { document.hidden ? stop() : start(); });
    start();
  }

  /* product image viewer: thumbnails swap the main image; click to zoom where you point */
  var viewer = document.querySelector('.viewer');
  if (viewer) {
    var main = viewer.querySelector('.viewer-main');
    var mimg = viewer.querySelector('.viewer-img');
    viewer.querySelectorAll('.thumb').forEach(function (b) {
      b.addEventListener('click', function () {
        viewer.querySelectorAll('.thumb').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true');
        main.classList.remove('zoomed');
        mimg.removeAttribute('srcset');
        mimg.src = b.getAttribute('data-full');
      });
    });
    main.addEventListener('click', function (e) {
      var r = main.getBoundingClientRect();
      mimg.style.setProperty('--zx', ((e.clientX - r.left) / r.width * 100) + '%');
      mimg.style.setProperty('--zy', ((e.clientY - r.top) / r.height * 100) + '%');
      main.classList.toggle('zoomed');
    });
    main.addEventListener('mousemove', function (e) {
      if (!main.classList.contains('zoomed')) return;
      var r = main.getBoundingClientRect();
      mimg.style.setProperty('--zx', ((e.clientX - r.left) / r.width * 100) + '%');
      mimg.style.setProperty('--zy', ((e.clientY - r.top) / r.height * 100) + '%');
    });
    main.addEventListener('mouseleave', function () { main.classList.remove('zoomed'); });
  }

  /* enquiry form */
  var form = document.getElementById('enquiry');
  if (form) {
    var started = Date.now();
    var params = new URLSearchParams(location.search);
    var model = params.get('model'), type = params.get('type');
    if (model && form.model.querySelector('option[value="' + model + '"]')) form.model.value = model;
    if (type) { var r = form.querySelector('input[name="type"][value="' + type + '"]'); if (r) r.checked = true; }
    var serial = form.querySelector('.field-serial');
    var syncType = function () { serial.hidden = form.type.value !== 'service'; };
    form.querySelectorAll('input[name="type"]').forEach(function (r) { r.addEventListener('change', syncType); });
    syncType();

    var status = form.querySelector('.form-status');
    var btn = form.querySelector('button[type="submit"]');
    var say = function (msg, ok) { status.textContent = msg; status.className = 'form-status ' + (ok ? 'ok' : 'err'); };

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = null;
      ['name', 'email', 'message'].forEach(function (n) {
        var f = form[n], v = f.value.trim();
        var invalid = !v || (n === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v));
        f.setAttribute('aria-invalid', invalid ? 'true' : 'false');
        if (invalid && !bad) bad = f;
      });
      if (bad) { say('Please add your name, a valid email address and a message.', false); bad.focus(); return; }
      var data = {};
      new FormData(form).forEach(function (v, k) { data[k] = v; });
      data.elapsed = Date.now() - started;
      btn.disabled = true; btn.textContent = 'Sending…'; say('', true);
      fetch('/api/enquiry', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
        .then(function (res) {
          if (res.ok && res.j.ok) {
            form.reset(); syncType();
            say('Thanks, your enquiry has been sent. We will reply by email as soon as we can.', true);
          } else {
            say((res.j && res.j.error) || 'Your enquiry could not be sent. Please email us instead.', false);
          }
        })
        .catch(function () { say('Your enquiry could not be sent. Please check your connection, or email us instead.', false); })
        .then(function () { btn.disabled = false; btn.textContent = 'Send enquiry'; });
    });
  }
})();
