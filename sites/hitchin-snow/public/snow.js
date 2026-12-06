/*! Hitchin Group snowfall v1.10 - no dependencies, no tracking, no cookies.
 *
 * Usage (one line, anywhere in the page, ideally just before </body>):
 *   <script src="/snow.js" defer><\/script>   (or paste this whole file inside a script tag)
 *
 * Optional settings, as attributes on that script tag:
 *   data-start="12-01"     first day of the season (MM-DD)        default 12-01
 *   data-end="01-06"       last day of the season (MM-DD)         default 01-06
 *   data-density="1"       1 = normal, 0.5 = lighter, 1.5 = heavier
 *   data-color="#ffffff"   flake colour
 *   data-toggle="left"     snow on/off button: left, right or false
 *   data-hat="auto"        Santa hat on the H of the top "Hitchin" logo: auto or false
 */
(function () {
  'use strict';
  if (window.__hitchinSnow) return;               // never run twice on one page
  window.__hitchinSnow = true;

  var tag = document.currentScript;
  var d = (tag && tag.dataset) || {};
  var cfg = {
    start: d.start || '12-01',
    end: d.end || '01-06',
    density: Math.min(Math.max(parseFloat(d.density) || 1, 0.1), 3),
    color: d.color || '#ffffff',
    toggle: d.toggle || 'left',
    hat: d.hat || 'auto'
  };

  // ---- Only snow in season, so the tag can stay installed all year ----
  function mmdd(s) { var p = String(s).split('-'); return (+p[0]) * 100 + (+p[1]); }
  var now = new Date();
  var today = (now.getMonth() + 1) * 100 + now.getDate();
  var a = mmdd(cfg.start), b = mmdd(cfg.end);
  var inSeason = a <= b ? (today >= a && today <= b) : (today >= a || today <= b);
  if (!inSeason) return;

  // ---- Visitor choice: remembered on/off, and respect "reduce motion" ----
  var KEY = 'hitchinSnow';
  function getPref() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function setPref(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  var reduceMotion = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var pref = getPref();
  var enabled = pref ? pref === 'on' : !reduceMotion;

  var canvas, ctx, sprite, btn;
  var flakes = [], W = 0, H = 0, dpr = 1;
  var raf = 0, last = 0, t = 0, running = false;

  // Settled snow: a height (px) per narrow column along the bottom edge
  var COL = 4, ground = [], cap = [], maxPile = 24;

  // Pre-render one soft flake with a faint shadow, so snow shows on white pages too
  function makeSprite() {
    var R = 16, P = 8, c = document.createElement('canvas');
    c.width = c.height = (R + P) * 2;
    var x = c.getContext('2d');
    x.shadowColor = 'rgba(0, 25, 50, 0.45)';
    x.shadowBlur = 8;
    x.fillStyle = cfg.color;
    x.beginPath();
    x.arc(R + P, R + P, R, 0, Math.PI * 2);
    x.fill();
    return c;
  }

  function newFlake(anywhere) {
    var r = 1 + Math.pow(Math.random(), 2) * 3.5;  // mostly small, some big
    return {
      x: Math.random() * W,
      y: anywhere ? Math.random() * H : -10,
      r: r,
      size: r * 3,                                  // drawn size in px (sprite has padding)
      vy: 18 + r * 14 + Math.random() * 10,         // bigger = nearer = faster
      amp: 8 + Math.random() * 22,
      freq: 0.4 + Math.random() * 1.1,
      ph: Math.random() * Math.PI * 2,
      o: 0.45 + Math.random() * 0.5
    };
  }

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth;
    H = window.innerHeight;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    var target = Math.round(Math.min(Math.max(W * H / 8500, 32), 285) * cfg.density);
    while (flakes.length < target) flakes.push(newFlake(true));
    flakes.length = target;

    maxPile = Math.round(Math.min(Math.max(H * 0.035, 14), 30));
    var n = Math.ceil(W / COL) + 2, old = ground;
    ground = []; cap = [];
    for (var i = 0; i < n; i++) {
      ground[i] = old.length ? old[Math.min(old.length - 1, Math.floor(i * old.length / n))] : 0;
      // uneven ceiling, so the snow settles in gentle drifts
      cap[i] = maxPile * (0.72 + 0.18 * Math.sin(i * 0.045 + 1) + 0.1 * Math.sin(i * 0.13));
    }
  }

  function settle(px, r) {
    var c = Math.round(px / COL), amt = r * 3.6;
    for (var j = -4; j <= 4; j++) {
      var k = c + j;
      if (k < 0 || k >= ground.length) continue;
      ground[k] = Math.min(cap[k], ground[k] + amt * (1 - Math.abs(j) / 5) / 4);
    }
  }

  function drawGround() {
    var n = ground.length, i;
    for (i = 0; i < n - 1; i++) {                 // let steep bits slump
      var d = ground[i] - ground[i + 1];
      if (d > 1.5) { ground[i] -= d * 0.2; ground[i + 1] += d * 0.2; }
      else if (d < -1.5) { ground[i] -= d * 0.2; ground[i + 1] += d * 0.2; }
    }
    var any = false;
    for (i = 0; i < n; i++) if (ground[i] > 0.5) { any = true; break; }
    if (!any) return;
    ctx.globalAlpha = 0.95;
    ctx.save();
    ctx.shadowColor = 'rgba(0, 25, 50, 0.35)';
    ctx.shadowBlur = 6;
    ctx.shadowOffsetY = -1;
    ctx.fillStyle = cfg.color;
    ctx.beginPath();
    ctx.moveTo(0, H + 10);
    ctx.lineTo(0, H - ground[0]);
    for (i = 1; i < n - 1; i++) {
      var x0 = i * COL, y0 = H - ground[i];
      var xm = (i + 0.5) * COL, ym = H - (ground[i] + ground[i + 1]) / 2;
      ctx.quadraticCurveTo(x0, y0, xm, ym);
    }
    ctx.lineTo(W, H - ground[n - 1]);
    ctx.lineTo(W, H + 10);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function frame(ts) {
    var dt = last ? Math.min((ts - last) / 1000, 0.05) : 0.016;
    last = ts;
    t += dt;
    var wind = Math.sin(t * 0.13) * 14 + Math.sin(t * 0.041) * 9;  // slow gusts

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    for (var i = 0; i < flakes.length; i++) {
      var f = flakes[i];
      f.y += f.vy * dt;
      f.x += wind * dt * (f.r / 2.5);
      f.ph += f.freq * dt;
      if (f.x < -40) f.x += W + 80; else if (f.x > W + 40) f.x -= W + 80;
      var s = f.size, px = f.x + Math.sin(f.ph) * f.amp;
      var gc = Math.round(px / COL), gh = (gc >= 0 && gc < ground.length) ? ground[gc] : 0;
      if (f.y + s * 0.2 >= H - gh) {
        if (px >= 0 && px <= W) settle(px, f.r);
        flakes[i] = newFlake(false); continue;
      }
      ctx.globalAlpha = f.o;
      ctx.drawImage(sprite, px - s / 2, f.y - s / 2, s, s);
    }
    drawGround();
    raf = requestAnimationFrame(frame);
  }

  function start() {
    if (running) return;
    if (!canvas) {
      canvas = document.createElement('canvas');
      canvas.setAttribute('aria-hidden', 'true');
      canvas.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;' +
        'pointer-events:none;z-index:2147483646;';
      ctx = canvas.getContext('2d');
      sprite = makeSprite();
      window.addEventListener('resize', function () { if (running) resize(); });
    }
    document.body.appendChild(canvas);
    resize();
    running = true;
    last = 0;
    raf = requestAnimationFrame(frame);
  }

  function stop() {
    running = false;
    cancelAnimationFrame(raf);
    if (canvas && canvas.parentNode) canvas.parentNode.removeChild(canvas);
  }

  function updateButton() {
    if (!btn) return;
    btn.setAttribute('aria-pressed', enabled ? 'true' : 'false');
    btn.setAttribute('aria-label', enabled ? 'Turn snow off' : 'Turn snow on');
    btn.title = btn.getAttribute('aria-label');
    btn.style.opacity = enabled ? '1' : '0.6';
  }

  function addButton() {
    if (cfg.toggle === 'false') return;
    btn = document.createElement('button');
    btn.type = 'button';
    // Snowflake icon as SVG (pure ASCII, so it shows correctly on any site)
    btn.innerHTML = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" ' +
      'stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true" ' +
      'style="display:block;margin:auto"><path d="M12 2v20M3.3 7l17.4 10M3.3 17L20.7 7' +
      'M9 4l3 2 3-2M9 20l3-2 3 2M4 10.5l2.6-1.5L6.4 5.6M20 13.5l-2.6 1.5.2 3.4' +
      'M4 13.5l2.6 1.5-.2 3.4M20 10.5l-2.6-1.5.2-3.4"/></svg>';
    btn.style.cssText = 'position:fixed;bottom:16px;' +
      (cfg.toggle === 'right' ? 'right' : 'left') + ':16px;z-index:2147483647;' +
      'width:40px;height:40px;border:0;border-radius:50%;cursor:pointer;' +
      'background:rgba(15,25,40,.6);color:#fff;line-height:0;' +
      'padding:0;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.25);';
    btn.addEventListener('click', function () {
      enabled = !enabled;
      setPref(enabled ? 'on' : 'off');
      enabled ? start() : stop();
      updateButton();
    });
    document.body.appendChild(btn);
    updateButton();
  }


  // ---- Santa hat on the H of the main "Hitchin ..." logo ----
  var HAT_SVG = '<svg viewBox="0 0 120 100" xmlns="http://www.w3.org/2000/svg" ' +
    'style="display:block;width:100%;height:100%;overflow:visible" aria-hidden="true">' +
    '<path d="M14 78 C22 46 44 16 78 10 C96 7 110 18 112 34 C112 42 106 48 100 46 ' +
    'C100 38 96 32 88 32 C84 46 86 62 94 80 Z" fill="#D42A3C"/>' +
    '<path d="M78 10 C96 7 110 18 112 34 C112 42 106 48 100 46 C100 38 96 32 88 32 ' +
    'C84 46 86 62 94 80 L78 80 C72 58 74 36 88 22 Z" fill="#A81E2E" opacity=".55"/>' +
    '<rect x="6" y="70" width="98" height="22" rx="11" fill="#fff" stroke="#DADADA" stroke-width="2"/>' +
    '<circle cx="104" cy="48" r="11" fill="#fff" stroke="#DADADA" stroke-width="2"/></svg>';

  // Find the H in the logo image: the boldest band of dark pixels, then its
  // first glyph from the left. Returns fractions of the image size.
  function findH(img) {
    var w = img.naturalWidth, h = img.naturalHeight;
    if (!w || !h) return null;
    var c = document.createElement('canvas'); c.width = w; c.height = h;
    var x = c.getContext('2d'); x.drawImage(img, 0, 0);
    var px;
    try { px = x.getImageData(0, 0, w, h).data; } catch (e) { return null; }
    function dark(i, j) {
      var k = (j * w + i) * 4;
      return px[k + 3] > 128 && (px[k] * 0.3 + px[k + 1] * 0.59 + px[k + 2] * 0.11) < 120;
    }
    var rows = [], i, j;
    for (j = 0; j < h; j++) { var n = 0; for (i = 0; i < w; i += 2) if (dark(i, j)) n++; rows.push(n); }
    var bands = [], start = -1, sum = 0;                  // bands of text lines
    for (j = 0; j <= h; j++) {
      if (j < h && rows[j] > 0) { if (start < 0) { start = j; sum = 0; } sum += rows[j]; }
      else if (start >= 0) { if (j - start > h * 0.04) bands.push({ a: start, b: j - 1, sum: sum }); start = -1; }
    }
    if (!bands.length) return null;
    // The heaviest line is "Hitchin". The hat goes on its first letter (the H),
    // unless another line sits above it (the Group logo's "The"): then it goes
    // on the last letter (the n), where there's clear space above.
    var best = bands[0];
    for (j = 1; j < bands.length; j++) if (bands[j].sum > best.sum) best = bands[j];
    var fromRight = best !== bands[0];
    function colHit(i) { for (var jj = best.a; jj <= best.b; jj++) if (dark(i, jj)) return true; return false; }
    var x0 = -1, x1 = -1, top = h, step = fromRight ? -1 : 1, i0 = fromRight ? w - 1 : 0;
    for (i = i0; i >= 0 && i < w; i += step) {
      var hit = colHit(i);
      if (hit && x0 < 0) x0 = i;
      if (!hit && x0 >= 0) { x1 = i - step; break; }
    }
    if (x0 < 0 || x1 < 0) return null;
    if (x1 < x0) { var tmp = x0; x0 = x1; x1 = tmp; }
    if (x1 - x0 < 4) return null;
    for (i = x0; i <= x1; i++) for (j = best.a; j <= best.b; j++) if (dark(i, j)) { if (j < top) top = j; break; }
    var bottom = top;                                     // bottom of the H
    for (j = best.b; j >= top; j--) { var any = false; for (i = x0; i <= x1; i++) if (dark(i, j)) { any = true; break; } if (any) { bottom = j; break; } }
    return { x0: x0 / w, x1: (x1 + 1) / w, top: top / h, bottom: (bottom + 1) / h, n: fromRight };
  }

  function addHat() {
    if (cfg.hat === 'false') return;
    var imgs = document.querySelectorAll('.image-component img, img'), img = null;
    for (var k = 0; k < imgs.length; k++) {
      if (/hitchin/i.test(imgs[k].alt || '') && !imgs[k].closest('.gallery-component')) { img = imgs[k]; break; }
    }
    if (!img) return;
    function place() {
      var g = findH(img);
      if (!g) return;
      // The hat lives beside the logo, not inside it: Carrd's load-in "wipe"
      // masks the logo's own box, which would clip the top of the hat.
      var comp = img.closest('.image-component') || img.parentNode;
      var host = comp.parentNode;
      if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
      var hat = host.querySelector('.hitchin-hat');
      if (!hat) {
        hat = document.createElement('div');
        hat.className = 'hitchin-hat';
        hat.innerHTML = HAT_SVG;
        hat.style.cssText = 'position:absolute;margin:0;padding:0;max-width:none;pointer-events:none;z-index:2;' +
          'opacity:0;transform:translateY(-8px);' +
          'transition:opacity .4s ease,transform .5s cubic-bezier(.3,1.6,.5,1);';
        host.appendChild(hat);
      }
      function pos() {
        var ir = img.getBoundingClientRect();
        if (!ir.width) { hat.style.display = 'none'; return; }
        hat.style.display = '';
        // measure from the hat's real containing block, wherever that ends up
        var cb = hat.offsetParent || host, cr = cb.getBoundingClientRect();
        var hr = { left: cr.left + cb.clientLeft, top: cr.top + cb.clientTop };
        var hw = (g.x1 - g.x0) * ir.width, hh = (g.bottom - g.top) * ir.height;
        var bw = hw * (g.n ? 1.3 : 1.42);                  // hat width
        var bh = bw * 100 / 120;
        // brim (5%-87% of the hat's width) covers the letter with a little to spare
        var left = ir.left - hr.left + g.x0 * ir.width - hw * (g.n ? -0.04 : 0.07) - bw * 0.05;
        // over the top of the H; on the n it rests on the arch so the letter still reads
        var brimY = ir.top - hr.top + g.top * ir.height + (g.n ? -bh * 0.055 : hh * 0.12);
        hat.style.width = bw + 'px';
        hat.style.height = bh + 'px';
        hat.style.left = left + 'px';
        hat.style.top = (brimY - bh * 0.84) + 'px';
      }
      pos();
      window.addEventListener('resize', pos);
      if (window.ResizeObserver) new ResizeObserver(pos).observe(img);
      // Pop the hat on once the logo has finished its own load-in animation
      var tries = 0;
      (function reveal() {
        var cs = getComputedStyle(comp), busy = false;
        if ((cs.maskImage && cs.maskImage !== 'none') || (cs.webkitMaskImage && cs.webkitMaskImage !== 'none') ||
            parseFloat(cs.opacity) < 1 || /is-loading/.test(document.body.className)) busy = true;
        if (busy && tries++ < 40) return setTimeout(reveal, 100);
        pos();
        hat.style.opacity = '1';
        hat.style.transform = 'none';
      })();
    }
    if (img.complete && img.naturalWidth) place(); else img.addEventListener('load', place);
  }

  // Stop drawing while the tab is hidden (saves battery)
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) stop(); else if (enabled) start();
  });

  function init() {
    addButton();
    try { addHat(); } catch (e) {}
    if (enabled && !document.hidden) start();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
