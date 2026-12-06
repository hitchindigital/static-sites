/*! Hitchin Group checkers v1.2 — domain search (Porkbun) and broadband availability (ICUK).
 *
 * Usage (e.g. in a Carrd embed):
 *   <div data-hitchin-check="domains"   data-color="#F37969" data-cta="#subscribe"></div>
 *   <div data-hitchin-check="broadband" data-color="#9D8FBE" data-cta="#subscribe"></div>
 *   <script src="https://check.hitchin.digital/widgets.js" defer></script>
 *
 * Optional attributes:
 *   data-color   brand colour for buttons and highlights
 *   data-cta     where "Register" / "Ask about this" goes (a #section or a URL)
 *   data-demo    show sample results without calling the API (for previews)
 */
(function () {
  'use strict';
  var script = document.currentScript;
  var API = script ? new URL(script.src).origin : 'https://check.hitchin.digital';

  var CSS = '' +
    '.hgc{--c:#4A4847;font:inherit;color:inherit;text-align:left;max-width:100%;line-height:1.5}' +
    '.hgc *{box-sizing:border-box}.hgc [hidden]{display:none!important}' +
    '.hgc-row{display:flex;gap:.5rem;flex-wrap:wrap}' +
    '.hgc-in,.hgc-sel{flex:1 1 12rem;min-width:0;height:3rem;padding:0 1rem;border:1px solid rgba(0,0,0,.18);border-radius:.5rem;background:#fff;font:inherit;color:#4A4847;font-size:1rem}' +
    '.hgc-in:focus,.hgc-sel:focus{outline:2px solid var(--c);outline-offset:1px}' +
    '.hgc-sel{-webkit-appearance:none;appearance:none;padding-right:2.75rem;cursor:pointer;text-overflow:ellipsis;background:#fff url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 16 16%27%3E%3Cpath d=%27M3 6l5 5 5-5%27 fill=%27none%27 stroke=%27%234A4847%27 stroke-width=%272%27 stroke-linecap=%27round%27 stroke-linejoin=%27round%27/%3E%3C/svg%3E") no-repeat right 1rem center/1rem}' +
    '.hgc-btn{height:3rem;padding:0 1.5rem;border:0;border-radius:.5rem;background:var(--c);color:#fff;font:inherit;font-size:1rem;font-weight:500;cursor:pointer;white-space:nowrap}' +
    '.hgc-btn[disabled]{opacity:.6;cursor:default}' +
    '.hgc-msg{margin:.75rem 0 0;font-size:.9rem;opacity:.85}' +
    '.hgc-list{list-style:none;margin:1rem 0 0;padding:0;display:grid;gap:.5rem}' +
    '.hgc-item{display:flex;align-items:center;gap:.75rem;padding:.75rem 1rem;border:1px solid rgba(0,0,0,.1);border-radius:.5rem;background:rgba(255,255,255,.6)}' +
    '.hgc-name{flex:1;font-weight:500;word-break:break-all}.hgc input,.hgc select,.hgc button{font-family:inherit;letter-spacing:inherit}' +
    '.hgc-tag{font-size:.8rem;padding:.2rem .6rem;border-radius:1rem;background:rgba(0,0,0,.07);white-space:nowrap}' +
    '.hgc-tag.ok{background:var(--c);color:#fff}' +
    '.hgc-link{font-size:.9rem;font-weight:500;color:inherit;text-decoration:underline;white-space:nowrap}' +
    '.hgc-link:hover{color:var(--c)}' +
    '.hgc-opt{display:block;padding:1rem;border:1px solid rgba(0,0,0,.1);border-left:4px solid var(--c);border-radius:.5rem;background:rgba(255,255,255,.6)}' +
    '.hgc-opt b{display:block;font-weight:600;line-height:1.4;margin-bottom:.25rem}' +
    '.hgc-opt span{display:block;font-size:.9rem;line-height:1.5;opacity:.85}' +
    '.hgc-cta{margin-top:1rem}' +
    '.hgc-cta .hgc-btn{display:inline-flex;align-items:center;text-decoration:none}' +
    '.hgc-small{font-size:.75rem;opacity:.7;margin-top:.75rem}';

  function addStyles() {
    if (document.getElementById('hgc-styles')) return;
    var s = document.createElement('style');
    s.id = 'hgc-styles';
    s.textContent = CSS;
    document.head.appendChild(s);
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function call(path, opts) {
    return fetch(API + path, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (d) {
        if (!r.ok) { var e = new Error(d.error || 'error'); e.code = d.error; e.status = r.status; throw e; }
        return d;
      });
    });
  }

  function friendly(err) {
    if (err.status === 429) return 'Lots of searches right now. Please try again in a minute.';
    if (err.code === 'invalid name') return 'Please enter a name using letters, numbers and hyphens.';
    if (err.code === 'invalid postcode') return 'Please enter a full UK postcode, e.g. SG5 1JE.';
    if (err.code === 'not configured') return 'The checker isn\'t switched on yet. Please get in touch and we\'ll check for you.';
    return 'Sorry, we couldn\'t check that just now. Please try again, or get in touch.';
  }

  // Go to the CTA; if it's a Carrd form section, put a note in its message box
  function goCta(cta, note) {
    if (!cta) return;
    if (cta.charAt(0) !== '#') { window.location.href = cta; return; }
    window.location.hash = cta;
    setTimeout(function () {
      var sec = document.getElementById(cta.slice(1) + '-section') || document.querySelector(cta);
      var box = sec && sec.querySelector('textarea');
      if (box && note && !box.value) { box.value = note; box.dispatchEvent(new Event('input', { bubbles: true })); }
    }, 400);
  }

  function ctaLink(cta, label, note) {
    var a = el('a', 'hgc-link', label);
    a.href = cta || '#';
    a.addEventListener('click', function (e) { e.preventDefault(); goCta(cta, note); });
    return a;
  }

  /* ------------------------------------------------------------ domains */

  var DEMO_DOMAINS = function (q) {
    var label = q.split('.')[0] || 'example';
    return Promise.resolve({ results: [
      { domain: label + '.co.uk', available: true },
      { domain: label + '.uk', available: true },
      { domain: label + '.com', available: false },
      { domain: label + '.org.uk', available: true },
      { domain: label + '.net', available: false },
      { domain: label + '.org', available: true }
    ] });
  };

  function domains(root, opts) {
    var form = el('form', 'hgc-row');
    var input = el('input', 'hgc-in');
    input.type = 'text';
    input.placeholder = 'yourbusiness';
    input.setAttribute('aria-label', 'Domain name to search for');
    input.autocomplete = 'off';
    input.spellcheck = false;
    var btn = el('button', 'hgc-btn', 'Search');
    btn.type = 'submit';
    form.appendChild(input); form.appendChild(btn);
    var msg = el('p', 'hgc-msg'); msg.hidden = true; msg.setAttribute('role', 'status');
    var list = el('ul', 'hgc-list'); list.hidden = true;
    root.appendChild(form); root.appendChild(msg); root.appendChild(list);

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var q = input.value.trim();
      if (!q) { input.focus(); return; }
      btn.disabled = true; btn.textContent = 'Searching…';
      msg.hidden = true; list.hidden = true; list.textContent = '';
      var job = opts.demo ? DEMO_DOMAINS(q) : call('/api/domain?q=' + encodeURIComponent(q));
      job.then(function (d) {
        d.results.forEach(function (r) {
          var li = el('li', 'hgc-item');
          li.appendChild(el('span', 'hgc-name', r.domain));
          if (r.available) {
            li.appendChild(el('span', 'hgc-tag ok', r.premium ? 'Available (premium)' : 'Available'));
            li.appendChild(ctaLink(opts.cta, 'Register', 'I\'d like to register ' + r.domain + '.'));
          } else if (r.unsupported) {
            li.appendChild(el('span', 'hgc-tag', 'Ask us'));
          } else if (r.unknown) {
            li.appendChild(el('span', 'hgc-tag', 'Couldn\'t check'));
          } else {
            li.appendChild(el('span', 'hgc-tag', 'Taken'));
            li.appendChild(ctaLink(opts.cta, 'Transfer?', 'I already own ' + r.domain + ' and would like to transfer it.'));
          }
          list.appendChild(li);
        });
        list.hidden = false;
      }).catch(function (err) {
        msg.textContent = friendly(err); msg.hidden = false;
      }).then(function () {
        btn.disabled = false; btn.textContent = 'Search';
      });
    });
  }

  /* ---------------------------------------------------------- broadband */

  var DEMO_ADDRESSES = function (pc) {
    return Promise.resolve({ postcode: pc.toUpperCase(), addresses: [
      { label: '14 Brand Street, Hitchin', address: { demo: 1 } },
      { label: '16b Brand Street, Hitchin', address: { demo: 2 } },
      { label: '18 Brand Street, Hitchin', address: { demo: 3 } }
    ] });
  };
  var DEMO_AVAIL = function () {
    return Promise.resolve({ options: [
      { name: 'Full fibre', note: 'Fibre all the way to the building', down: 1000, up: 115 },
      { name: 'Superfast fibre', note: 'Fibre to the cabinet (SOGEA / FTTC)', down: 80, up: 20 }
    ] });
  };

  function mbps(n) { return n >= 1000 ? (n / 1000).toString().replace(/\.0$/, '') + ' Gbps' : Math.round(n) + ' Mbps'; }

  function broadband(root, opts) {
    var form = el('form', 'hgc-row');
    var input = el('input', 'hgc-in');
    input.type = 'text';
    input.placeholder = 'Your postcode';
    input.setAttribute('aria-label', 'Postcode');
    input.autocomplete = 'postal-code';
    var btn = el('button', 'hgc-btn', 'Check');
    btn.type = 'submit';
    form.appendChild(input); form.appendChild(btn);

    var pick = el('div', 'hgc-row'); pick.hidden = true; pick.style.marginTop = '.75rem';
    var sel = el('select', 'hgc-sel');
    sel.setAttribute('aria-label', 'Choose your address');
    pick.appendChild(sel);

    var msg = el('p', 'hgc-msg'); msg.hidden = true; msg.setAttribute('role', 'status');
    var list = el('div', 'hgc-list'); list.hidden = true;
    var cta = el('div', 'hgc-cta'); cta.hidden = true;
    var small = el('p', 'hgc-small', 'Speeds are estimates for the line, before any in-building wiring.'); small.hidden = true;
    [form, pick, msg, list, cta, small].forEach(function (n) { root.appendChild(n); });

    var current = [];
    var postcode = '';

    function reset() { msg.hidden = true; list.hidden = true; list.textContent = ''; cta.hidden = true; small.hidden = true; }
    function busy(on, label) { btn.disabled = on; btn.textContent = on ? (label || 'Checking…') : 'Check'; sel.disabled = on; }

    function show(d, where) {
      list.textContent = '';
      if (!d.options || !d.options.length) {
        msg.textContent = 'We couldn\'t find a service we can offer at ' + where + '. Get in touch and we\'ll look at other options.';
        msg.hidden = false;
      } else {
        d.options.forEach(function (o) {
          var card = el('div', 'hgc-opt');
          card.appendChild(el('b', null, o.name));
          var sp = [];
          if (o.down) sp.push('Up to ' + mbps(o.down) + ' download');
          if (o.up) sp.push(mbps(o.up) + ' upload');
          card.appendChild(el('span', null, sp.join(' · ') || 'Available'));
          card.appendChild(el('span', null, o.note));
          list.appendChild(card);
        });
        list.hidden = false;
        small.hidden = false;
      }
      cta.textContent = '';
      var a = el('a', 'hgc-btn', d.options && d.options.length ? 'Ask about these options' : 'Get in touch');
      a.href = opts.cta || '#';
      a.addEventListener('click', function (e) {
        e.preventDefault();
        goCta(opts.cta, 'Broadband enquiry for ' + where + '.');
      });
      cta.appendChild(a);
      cta.hidden = false;
    }

    function check(payload, where) {
      reset(); busy(true);
      var job = opts.demo ? DEMO_AVAIL() : call('/api/broadband/availability', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload)
      });
      job.then(function (d) { show(d, where); })
        .catch(function (err) { msg.textContent = friendly(err); msg.hidden = false; })
        .then(function () { busy(false); });
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var pc = input.value.trim();
      if (!pc) { input.focus(); return; }
      reset(); pick.hidden = true; busy(true, 'Finding…');
      var job = opts.demo ? DEMO_ADDRESSES(pc) : call('/api/broadband/addresses?postcode=' + encodeURIComponent(pc));
      job.then(function (d) {
        postcode = d.postcode;
        current = d.addresses || [];
        sel.textContent = '';
        var first = el('option', null, current.length ? 'Choose your address (' + current.length + ')' : 'No addresses found');
        first.value = ''; sel.appendChild(first);
        current.forEach(function (a, i) { var o = el('option', null, a.label); o.value = String(i); sel.appendChild(o); });
        var none = el('option', null, 'My address isn\'t listed'); none.value = 'none'; sel.appendChild(none);
        pick.hidden = false;
        sel.focus();
      }).catch(function (err) {
        msg.textContent = friendly(err); msg.hidden = false;
      }).then(function () { busy(false); });
    });

    sel.addEventListener('change', function () {
      if (sel.value === '') return;
      if (sel.value === 'none') { check({ postcode: postcode }, postcode); return; }
      var a = current[Number(sel.value)];
      check({ address: a.address }, a.label + ', ' + postcode);
    });
  }

  /* ---------------------------------------------------------------- init */

  // Pick up the font and colour of the nearest body text, so the widget
  // looks native on page builders (like Carrd) that style text per element.
  function matchText(n) {
    var scope = n.closest('section') || document.body;
    var ref = scope.querySelector('.text-component.style-2, p.text-component, p');
    if (!ref || n.contains(ref)) return;
    var cs = getComputedStyle(ref);
    n.style.fontFamily = cs.fontFamily;
    n.style.color = cs.color;
    n.style.letterSpacing = cs.letterSpacing;
    n.style.fontWeight = cs.fontWeight;
  }

  function init() {
    addStyles();
    var nodes = document.querySelectorAll('[data-hitchin-check]');
    for (var i = 0; i < nodes.length; i++) {
      var n = nodes[i];
      if (n.getAttribute('data-hgc-ready')) continue;
      n.setAttribute('data-hgc-ready', '1');
      n.classList.add('hgc');
      if (n.dataset.color) n.style.setProperty('--c', n.dataset.color);
      matchText(n);
      var opts = { cta: n.dataset.cta || '', demo: n.hasAttribute('data-demo') };
      if (n.dataset.hitchinCheck === 'domains') domains(n, opts);
      else if (n.dataset.hitchinCheck === 'broadband') broadband(n, opts);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
