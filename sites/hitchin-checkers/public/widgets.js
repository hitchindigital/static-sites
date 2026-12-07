/*! Hitchin Group checkers v2.4 — domain search (Porkbun) and broadband availability (ICUK).
 *
 * Usage (e.g. in a Carrd embed):
 *   <div data-hitchin-check="domains"   data-color="#F37969" data-cta="#register"></div>
 *   <div data-hitchin-check="broadband" data-color="#9D8FBE" data-cta="#quote" data-contact="#subscribe"></div>
 *   <script src="https://check.hitchin.digital/widgets.js" defer></script>
 *
 * Optional attributes:
 *   data-color    brand colour for buttons and highlights
 *   data-cta      where "Register" / "Get a quote" goes (a #section or a URL)
 *   data-contact  where the general "Get in touch" goes (defaults to data-cta)
 *   data-demo     show sample results without calling the API (for previews)
 *
 * On Carrd pages the inputs and buttons copy the site's own form and button
 * styles, so the widget looks like part of the page.
 */
(function () {
  'use strict';
  var script = document.currentScript;
  var API = script ? new URL(script.src).origin : 'https://check.hitchin.digital';
  var GREEN = '#2B7A3F'; // 5:1 on the page background

  var CSS = '' +
    '.hgc{--c:#4A4847;font:inherit;color:inherit;text-align:left;max-width:100%;line-height:1.5}' +
    '.hgc *{box-sizing:border-box}.hgc [hidden]{display:none!important}' +
    '.hgc input,.hgc select,.hgc button{font-family:inherit;letter-spacing:inherit}' +
    '.hgc-row{display:flex;gap:.75rem;flex-wrap:wrap}' +
    // Inputs: the site's own form style via variables, with sensible fallbacks
    '.hgc-in,.hgc-sel{flex:1 1 12rem;min-width:0;height:var(--in-h,3rem);padding:0 var(--in-px,1rem);' +
      'border:var(--in-border,1px solid rgba(0,0,0,.18));border-radius:var(--in-r,.5rem);' +
      'background-color:var(--in-bg,#fff);color:var(--in-c,#4A4847);font-size:var(--in-fs,1rem);' +
      'font-weight:var(--in-fw,inherit);box-shadow:var(--in-sh,none);outline:0}' +
    '.hgc-in::placeholder{color:var(--in-ph,rgba(0,0,0,.45));opacity:1}' +
    '.hgc-in:focus,.hgc-sel:focus{box-shadow:0 0 0 2px var(--c)}' +
    '.hgc-sel{-webkit-appearance:none;appearance:none;padding-right:2.75rem;cursor:pointer;text-overflow:ellipsis;' +
      'background-image:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 16 16%27%3E%3Cpath d=%27M3 6l5 5 5-5%27 fill=%27none%27 stroke=%27%234A4847%27 stroke-width=%272%27 stroke-linecap=%27round%27 stroke-linejoin=%27round%27/%3E%3C/svg%3E");' +
      'background-repeat:no-repeat;background-position:right 1rem center;background-size:1rem}' +
    // Buttons: the site's own button style via variables
    '.hgc-btn{display:inline-flex;align-items:center;justify-content:center;height:var(--b-h,3rem);padding:0 var(--b-px,1.5rem);' +
      'border:0;border-radius:var(--b-r,.5rem);background:var(--c);color:var(--b-c,#fff);font-size:var(--b-fs,1rem);' +
      'font-weight:var(--b-fw,500);text-transform:var(--b-tt,none);cursor:pointer;white-space:nowrap;text-decoration:none;' +
      'transition:filter .2s ease,opacity .2s ease}' +
    '.hgc-btn:hover{filter:brightness(1.06)}' +
    '.hgc-row>.hgc-btn{height:var(--in-h,var(--b-h,3rem))}' +
    '.hgc-btn[disabled],.hgc-btn.off{opacity:.45;cursor:default;filter:none}' +
    '.hgc-btn.sm{height:auto;min-height:2.25rem;padding:.35rem 1rem;font-size:.9rem}' +
    '.hgc-msg{margin:.75rem 0 0;font-size:.9rem;opacity:.85}' +
    '.hgc-list{list-style:none;margin:1rem 0 0;padding:0;display:grid;gap:.5rem}' +
    '.hgc-item{display:grid;grid-template-columns:minmax(0,1fr) auto auto;grid-template-areas:"name price btn" "tag price btn";align-items:center;gap:.3rem 1rem;padding:.6rem .75rem .6rem 1rem;border:1px solid rgba(0,0,0,.1);border-radius:var(--b-r,.5rem);background:rgba(255,255,255,.6)}' +
    '.hgc-name{grid-area:name;font-weight:500;overflow-wrap:anywhere}' +
    '.hgc-item>.hgc-tag{grid-area:tag;justify-self:start}' +
    '.hgc-item>.hgc-btn,.hgc-item>.hgc-link{grid-area:btn}' +
    '.hgc-tag{font-size:.8rem;padding:.15rem .6rem;border-radius:1rem;white-space:nowrap;border:1px solid rgba(0,0,0,.12);opacity:.8}' +
    '.hgc-tag.ok{border-color:' + GREEN + ';color:' + GREEN + ';opacity:1;font-weight:500}' +
    '.hgc-tag.ok::before{content:"";display:inline-block;width:.45rem;height:.45rem;border-radius:50%;background:' + GREEN + ';margin-right:.4rem;vertical-align:.08em}' +
    '.hgc-price{grid-area:price;text-align:right;line-height:1.25;white-space:nowrap}' +
    '.hgc-price b{font-weight:600;font-size:1.05rem}' +
    '.hgc-price small{display:block;font-size:.75rem;opacity:.75}' +
    '@media (max-width:480px){.hgc-item{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"name name" "tag tag" "price btn"}.hgc-price{text-align:left}}' +
    '.hgc-link{font-size:.9rem;font-weight:500;color:inherit;text-decoration:underline;white-space:nowrap;padding:0 .25rem}' +
    '.hgc-link:hover{color:var(--c)}' +
    // Selectable broadband options
    '.hgc-opt{position:relative;display:block;padding:1rem 1rem 1rem 3rem;border:2px solid rgba(0,0,0,.1);border-radius:var(--b-r,.5rem);background:rgba(255,255,255,.6);cursor:pointer;transition:border-color .15s ease,background .15s ease}' +
    '.hgc-opt:hover{border-color:var(--c)}' +
    '.hgc-opt input{position:absolute;opacity:0;pointer-events:none}' +
    '.hgc-opt::before{content:"";position:absolute;left:1rem;top:1.2rem;width:1.1rem;height:1.1rem;border-radius:50%;border:2px solid rgba(0,0,0,.3);background:#fff}' +
    '.hgc-opt.on{border-color:var(--c);background:#fff}' +
    '.hgc-opt.on::before{border-color:var(--c);background:var(--c);box-shadow:inset 0 0 0 3px #fff}' +
    '.hgc-opt:focus-within{box-shadow:0 0 0 2px var(--c)}' +
    '.hgc-opt b{display:block;font-weight:600;line-height:1.4;margin-bottom:.25rem}' +
    '.hgc-opt span{display:block;font-size:.9rem;line-height:1.5;opacity:.85}' +
    '.hgc-opt .hgc-from{margin-top:.5rem;font-size:.95rem;opacity:1}' +
    '.hgc-from b{display:inline;font-size:1.1rem;margin:0}' +
    '.hgc-more{margin-top:1.5rem}' +
    '.hgc-more>p{font-weight:600;margin:0 0 .5rem}' +
    '.hgc-grp{border-top:1px solid rgba(0,0,0,.1)}' +
    '.hgc-grp:last-child{border-bottom:1px solid rgba(0,0,0,.1)}' +
    '.hgc-grp>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:.75rem;padding:.8rem .25rem;font-weight:500}' +
    '.hgc-grp>summary::-webkit-details-marker{display:none}' +
    '.hgc-grp>summary::after{content:"";margin-left:auto;width:.55rem;height:.55rem;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(45deg);transition:transform .2s ease;opacity:.6}' +
    '.hgc-grp[open]>summary::after{transform:rotate(-135deg)}' +
    '.hgc-grp>summary small{font-weight:400;font-size:.85rem;opacity:.7}' +
    '.hgc-grp>summary:hover{color:var(--c)}' +
    '.hgc-grp>summary:focus-visible{outline:2px solid var(--c);outline-offset:2px}' +
    '.hgc-grp .hgc-list{margin:0 0 1rem}' +
    '.hgc-grp .hgc-msg{margin:0 0 1rem}' +
    '.hgc-cta{margin-top:1rem}' +
    '.hgc-small{font-size:.75rem;opacity:.7;margin-top:.75rem}' +
    '@media (max-width:480px){.hgc-row>.hgc-btn{flex:1 1 100%}}';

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

  // Go to the CTA; if it's a Carrd form section, fill in the message (and postcode, if asked)
  function goCta(cta, note, fill) {
    if (!cta) return;
    if (cta.charAt(0) !== '#') { window.location.href = cta; return; }
    window.location.hash = cta;
    setTimeout(function () {
      var sec = document.getElementById(cta.slice(1) + '-section') || document.querySelector(cta);
      if (!sec) return;
      var set = function (f, v) { f.value = v; f.dispatchEvent(new Event('input', { bubbles: true })); };
      var box = sec.querySelector('textarea');
      if (box && note) set(box, note);
      if (fill && fill.postcode) {
        var pc = [].slice.call(sec.querySelectorAll('input')).filter(function (i) {
          return /post\s*code/i.test((i.placeholder || '') + ' ' + (i.name || '') + ' ' + (i.getAttribute('aria-label') || ''));
        })[0];
        if (pc && !pc.value) set(pc, fill.postcode);
      }
    }, 400);
  }

  /* -------------------------------------------- match the host site's style */

  function matchSite(n) {
    var scope = n.closest('section') || document.body;
    // Body text
    var ref = scope.querySelector('.text-component.style-2, p.text-component, p');
    if (ref && !n.contains(ref)) {
      var t = getComputedStyle(ref);
      n.style.fontFamily = t.fontFamily;
      n.style.color = t.color;
      n.style.letterSpacing = t.letterSpacing;
      n.style.fontWeight = t.fontWeight;
    }
    // Form inputs (Carrd forms live in hidden sections, which is fine for getComputedStyle)
    var input = document.querySelector('.form-component input[type=text], .form-component input[type=email], form input[type=text]');
    if (input && !n.contains(input)) {
      var i = getComputedStyle(input);
      var ph = getComputedStyle(input, '::placeholder');
      setVars(n, {
        '--in-h': i.height !== 'auto' ? i.height : '',
        '--in-px': i.paddingLeft,
        '--in-r': i.borderRadius,
        '--in-bg': i.backgroundColor,
        '--in-c': i.color,
        '--in-fs': i.fontSize,
        '--in-fw': i.fontWeight,
        '--in-sh': i.boxShadow,
        '--in-border': i.borderTopWidth + ' ' + i.borderTopStyle + ' ' + i.borderTopColor,
        '--in-ph': ph && ph.color
      });
    }
    // Buttons: prefer the form's submit button, else a page button
    var btn = document.querySelector('.form-component button[type=submit], .form-component .actions button, .form-component input[type=submit], .buttons-component a');
    if (btn && !n.contains(btn)) {
      var b = getComputedStyle(btn);
      setVars(n, {
        '--b-h': b.height !== 'auto' ? b.height : '',
        '--b-px': b.paddingLeft,
        '--b-r': b.borderRadius,
        '--b-c': b.color,
        '--b-fs': b.fontSize,
        '--b-fw': b.fontWeight,
        '--b-tt': b.textTransform
      });
    }
  }

  function setVars(n, vars) {
    for (var k in vars) if (vars[k]) n.style.setProperty(k, vars[k]);
  }

  /* ------------------------------------------------------------ domains */

  var DEMO_DOMAINS = function (q) {
    var label = q.split('.')[0] || 'example';
    return Promise.resolve({ results: [
      { domain: label + '.co.uk', available: true, price: { year: 10 } },
      { domain: label + '.uk', available: true, price: { year: 10 } },
      { domain: label + '.com', available: false },
      { domain: label + '.org.uk', available: true, price: { year: 10 } },
      { domain: label + '.net', available: false },
      { domain: label + '.org', available: true, price: { year: 14 } }
    ], label: label, groups: [{ key: 'business', label: 'Business', count: 15 }, { key: 'tech', label: 'Tech and digital', count: 14 }] });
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
    var more = el('div', 'hgc-more'); more.hidden = true;
    root.appendChild(form); root.appendChild(msg); root.appendChild(list); root.appendChild(more);

    function item(r) {
      var li = el('li', 'hgc-item');
      li.appendChild(el('span', 'hgc-name', r.domain));
      if (r.available) {
        li.appendChild(el('span', 'hgc-tag ok', r.premium ? 'Available (premium)' : 'Available'));
        var pr = el('span', 'hgc-price'), note = '';
        if (r.price) {
          pr.appendChild(el('b', null, '\u00a3' + r.price.year));
          pr.appendChild(document.createTextNode(' a year'));
          pr.appendChild(el('small', null, 'inc. VAT'));
          note = ' (\u00a3' + r.price.year + ' a year inc. VAT)';
        } else if (r.premium) {
          pr.appendChild(el('small', null, 'Price on request'));
        }
        if (pr.firstChild) li.appendChild(pr);
        var reg = el('a', 'hgc-btn sm', 'Register');
        reg.href = opts.cta || '#';
        reg.addEventListener('click', function (ev) {
          ev.preventDefault();
          goCta(opts.cta, 'Please register ' + r.domain + ' for me' + note + '.');
        });
        li.appendChild(reg);
      } else if (r.unsupported) {
        li.appendChild(el('span', 'hgc-tag', 'Ask us'));
      } else if (r.unknown) {
        li.appendChild(el('span', 'hgc-tag', 'Couldn\'t check'));
      } else {
        li.appendChild(el('span', 'hgc-tag', 'Taken'));
        var tr = el('a', 'hgc-link', 'Transfer?');
        tr.href = opts.cta || '#';
        tr.addEventListener('click', function (ev) {
          ev.preventDefault();
          goCta(opts.cta, 'I already own ' + r.domain + ' and would like to transfer it to you.');
        });
        li.appendChild(tr);
      }
      return li;
    }

    // In the extra groups, show what can be registered first, cheapest first
    function rank(results) {
      return results.slice().sort(function (x, y) {
        var ax = x.available ? 0 : 1, ay = y.available ? 0 : 1;
        if (ax !== ay) return ax - ay;
        return ((x.price && x.price.year) || 9999) - ((y.price && y.price.year) || 9999);
      });
    }

    function groups(label, defs) {
      more.textContent = '';
      if (!defs || !defs.length) { more.hidden = true; return; }
      more.appendChild(el('p', null, 'More endings'));
      defs.forEach(function (g) {
        var det = el('details', 'hgc-grp');
        var sum = el('summary');
        sum.appendChild(document.createTextNode(g.label + ' '));
        sum.appendChild(el('small', null, g.count + ' endings'));
        det.appendChild(sum);
        var gmsg = el('p', 'hgc-msg', 'Checking\u2026'); gmsg.setAttribute('role', 'status');
        var gl = el('ul', 'hgc-list'); gl.hidden = true;
        det.appendChild(gmsg); det.appendChild(gl);
        var loaded = false;
        det.addEventListener('toggle', function () {
          if (!det.open || loaded) return;
          loaded = true;
          var job = opts.demo ? DEMO_DOMAINS(label) : call('/api/domain?q=' + encodeURIComponent(label) + '&group=' + encodeURIComponent(g.key));
          job.then(function (d) {
            rank(d.results).forEach(function (r) { gl.appendChild(item(r)); });
            gmsg.hidden = true; gl.hidden = false;
          }).catch(function (err) {
            loaded = false;
            gmsg.textContent = friendly(err) + ' Close and reopen to try again.';
          });
        });
        more.appendChild(det);
      });
      more.hidden = false;
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var q = input.value.trim();
      if (!q) { input.focus(); return; }
      btn.disabled = true; btn.textContent = 'Searching\u2026';
      msg.hidden = true; list.hidden = true; list.textContent = ''; more.hidden = true; more.textContent = '';
      var job = opts.demo ? DEMO_DOMAINS(q) : call('/api/domain?q=' + encodeURIComponent(q));
      job.then(function (d) {
        d.results.forEach(function (r) { list.appendChild(item(r)); });
        list.hidden = false;
        groups(d.label || q.split('.')[0], d.groups);
      }).catch(function (err) {
        msg.textContent = friendly(err); msg.hidden = false;
      }).then(function () {
        btn.disabled = false; btn.textContent = 'Search';
      });
    });
  }

  var DEMO_AVAIL = function () {
    return Promise.resolve({ options: [
      { name: 'Full fibre', note: 'Fibre all the way to the building', down: 1000, up: 115, from: 39 },
      { name: 'Superfast fibre', note: 'Fibre to the cabinet (SOGEA / FTTC)', down: 80, up: 20, from: 39 }
    ] });
  };

  function mbps(n) { return n >= 1000 ? (n / 1000).toString().replace(/\.0$/, '') + ' Gbps' : Math.round(n) + ' Mbps'; }
  function speeds(o) {
    var sp = [];
    if (o.down) sp.push('up to ' + mbps(o.down) + ' download');
    if (o.up) sp.push(mbps(o.up) + ' upload');
    return sp.join(', ');
  }
  var uid = 0;

  function broadband(root, opts) {
    var name = 'hgc-bb-' + (++uid);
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
    var list = el('div', 'hgc-list'); list.hidden = true; list.setAttribute('role', 'radiogroup');
    list.setAttribute('aria-label', 'Choose a connection');
    var cta = el('div', 'hgc-cta'); cta.hidden = true;
    var small = el('p', 'hgc-small', 'Speeds are estimates for the line, before any in-building wiring.'); small.hidden = true;
    [form, pick, msg, list, cta, small].forEach(function (n) { root.appendChild(n); });

    var current = [];
    var postcode = '';

    function reset() { msg.hidden = true; list.hidden = true; list.textContent = ''; cta.hidden = true; small.hidden = true; }
    function busy(on, label) { btn.disabled = on; btn.textContent = on ? (label || 'Checking…') : 'Check'; sel.disabled = on; }

    function show(d, where) {
      list.textContent = '';
      cta.textContent = '';
      var chosen = null;
      var go = el('a', 'hgc-btn');
      go.href = opts.cta || '#';

      if (!d.options || !d.options.length) {
        msg.textContent = 'We couldn\'t find a service we can offer at ' + where + '. Get in touch and we\'ll look at other options.';
        msg.hidden = false;
        go.textContent = 'Get in touch';
        go.addEventListener('click', function (e) {
          e.preventDefault();
          goCta(opts.contact, 'Broadband enquiry for ' + where + '.', { postcode: postcode });
        });
        cta.appendChild(go); cta.hidden = false;
        return;
      }

      go.textContent = 'Choose a connection above';
      go.classList.add('off');
      go.setAttribute('aria-disabled', 'true');
      go.addEventListener('click', function (e) {
        e.preventDefault();
        if (!chosen) { var f = list.querySelector('input'); if (f) f.focus(); return; }
        goCta(opts.cta,
          'Please quote for ' + chosen.name + ' (' + speeds(chosen) + (chosen.from ? ', from \u00a3' + chosen.from + ' per month +VAT' : '') + ') at ' + where + '.',
          { postcode: postcode });
      });

      d.options.forEach(function (o, i) {
        var card = el('label', 'hgc-opt');
        var radio = el('input');
        radio.type = 'radio'; radio.name = name; radio.value = String(i);
        card.appendChild(radio);
        card.appendChild(el('b', null, o.name));
        var sp = speeds(o);
        card.appendChild(el('span', null, sp ? sp.charAt(0).toUpperCase() + sp.slice(1) : 'Available'));
        card.appendChild(el('span', null, o.note));
        if (o.from) {
          var fr = el('span', 'hgc-from');
          fr.appendChild(document.createTextNode('From '));
          fr.appendChild(el('b', null, '\u00a3' + o.from));
          fr.appendChild(document.createTextNode(' per month +VAT'));
          card.appendChild(fr);
        }
        radio.addEventListener('change', function () {
          chosen = o;
          [].forEach.call(list.children, function (c) { c.classList.toggle('on', c === card); });
          go.textContent = 'Get a quote for this connection';
          go.classList.remove('off');
          go.removeAttribute('aria-disabled');
        });
        list.appendChild(card);
      });
      list.hidden = false;
      small.hidden = false;
      cta.appendChild(go);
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

  function init() {
    addStyles();
    var nodes = document.querySelectorAll('[data-hitchin-check]');
    for (var i = 0; i < nodes.length; i++) {
      var n = nodes[i];
      if (n.getAttribute('data-hgc-ready')) continue;
      n.setAttribute('data-hgc-ready', '1');
      n.classList.add('hgc');
      if (n.dataset.color) n.style.setProperty('--c', n.dataset.color);
      matchSite(n);
      var opts = {
        cta: n.dataset.cta || '',
        contact: n.dataset.contact || n.dataset.cta || '',
        demo: n.hasAttribute('data-demo')
      };
      if (n.dataset.hitchinCheck === 'domains') domains(n, opts);
      else if (n.dataset.hitchinCheck === 'broadband') broadband(n, opts);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
