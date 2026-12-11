(function () {
  // Old one-page site links (hitchin.digital/#seo etc.) go to the new pages
  var old = {
    '#websites': '/websites/', '#google-ads': '/google-ads/', '#seo': '/seo/',
    '#email-campaigns': '/email-marketing/', '#contact': '/contact/', '#quote': '/contact/',
    '#cal': '/contact/#book', '#ethos': '/about/#ethos', '#charity': '/about/#charity',
    '#carbon': '/about/#carbon', '#awards': '/about/#awards', '#group': '/about/#group',
    '#thedcc': '/thedcc/'
  };
  if (location.pathname === '/' && old[location.hash]) { location.replace(old[location.hash]); return; }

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

  // Enquiry form: posts JSON to the Worker, which emails it on
  var form = document.getElementById('enquiry');
  if (form) {
    var status = form.querySelector('.form-status');
    var btn = form.querySelector('button[type=submit]');
    var label = btn.textContent;
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var fd = new FormData(form), data = {};
      fd.forEach(function (v, k) { data[k] = data[k] ? data[k] + ', ' + v : v; });
      btn.disabled = true; btn.textContent = 'Sending…';
      status.textContent = ''; status.className = 'form-status';
      fetch('/api/contact', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, j: j }; }); })
        .then(function (res) {
          if (!res.ok || !res.j.ok) throw new Error(res.j.error || 'Your message could not be sent.');
          var done = document.getElementById('enquiry-done');
          done.querySelector('[data-name]').textContent = (data.name || '').split(' ')[0] || 'you';
          form.hidden = true; done.hidden = false; done.focus();
        })
        .catch(function (err) {
          status.className = 'form-status error';
          status.textContent = err.message + ' Please email ' + form.dataset.email + ' or call ' + form.dataset.phone + ' instead.';
          btn.disabled = false; btn.textContent = label;
        });
    });
  }
})();
