/*! Hitchin Group snowfall v1.2 - no dependencies, no tracking, no cookies.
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
    toggle: d.toggle || 'left'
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

  // Pre-rendered sprites: a soft round dot for distant flakes, and a few
  // six-armed crystal shapes for the nearer, bigger ones. A faint shadow
  // keeps them visible on white pages too.
  var SPR = 64, crystals = [];

  function makeDot() {
    var c = document.createElement('canvas'); c.width = c.height = SPR;
    var x = c.getContext('2d');
    x.shadowColor = 'rgba(0, 25, 50, 0.45)';
    x.shadowBlur = 8;
    x.fillStyle = cfg.color;
    x.beginPath(); x.arc(SPR / 2, SPR / 2, SPR * 0.3, 0, Math.PI * 2); x.fill();
    return c;
  }

  // variant: 0 = classic branched, 1 = feathery, 2 = star with tips
  function makeCrystal(variant) {
    var c = document.createElement('canvas'); c.width = c.height = SPR;
    var x = c.getContext('2d'), m = SPR / 2, L = SPR * 0.4;
    x.translate(m, m);
    x.shadowColor = 'rgba(0, 25, 50, 0.5)';
    x.shadowBlur = 4;
    x.strokeStyle = cfg.color;
    x.fillStyle = cfg.color;
    x.lineCap = 'round';
    x.lineJoin = 'round';
    x.lineWidth = SPR * 0.045;
    for (var i = 0; i < 6; i++) {
      x.save();
      x.rotate(i * Math.PI / 3);
      x.beginPath();
      x.moveTo(0, 0); x.lineTo(0, -L);                       // main arm
      var branches = variant === 1 ? [0.3, 0.5, 0.7] : variant === 2 ? [0.6] : [0.42, 0.7];
      for (var j = 0; j < branches.length; j++) {
        var y = -L * branches[j], bl = L * (variant === 2 ? 0.28 : 0.34 - j * 0.07);
        x.moveTo(0, y); x.lineTo(-bl * 0.75, y - bl * 0.7);
        x.moveTo(0, y); x.lineTo(bl * 0.75, y - bl * 0.7);
      }
      x.stroke();
      if (variant === 2) {                                    // little diamond tip
        x.beginPath();
        x.moveTo(0, -L - SPR * 0.04); x.lineTo(SPR * 0.035, -L + SPR * 0.03);
        x.lineTo(0, -L + SPR * 0.08); x.lineTo(-SPR * 0.035, -L + SPR * 0.03);
        x.closePath(); x.fill();
      }
      x.restore();
    }
    x.beginPath();                                            // hexagonal centre
    for (var k = 0; k < 6; k++) {
      var a = k * Math.PI / 3 + Math.PI / 6, rr = SPR * 0.075;
      k ? x.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : x.moveTo(Math.cos(a) * rr, Math.sin(a) * rr);
    }
    x.closePath(); x.fill();
    return c;
  }

  function newFlake(anywhere) {
    var r = 1.2 + Math.pow(Math.random(), 2.2) * 5.3;   // mostly small, some big
    var crystal = r > 2.5;
    return {
      x: Math.random() * W,
      y: anywhere ? Math.random() * H : -20,
      r: r,
      img: crystal ? crystals[(Math.random() * crystals.length) | 0] : sprite,
      size: crystal ? r * 3.7 : r * 3.3,              // drawn size in px
      vy: 16 + r * 9 + Math.random() * 10,          // bigger = nearer = faster
      amp: 8 + Math.random() * 22,
      freq: 0.4 + Math.random() * 1.1,
      ph: Math.random() * Math.PI * 2,
      rot: Math.random() * Math.PI,
      spin: crystal ? (Math.random() - 0.5) * 1.2 : 0,
      o: crystal ? 0.75 + Math.random() * 0.25 : 0.45 + Math.random() * 0.5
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
    var c = Math.round(px / COL), amt = r * 3.2;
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
      f.x += wind * dt * (f.r / 3.5);
      f.ph += f.freq * dt;
      f.rot += f.spin * dt;
      if (f.x < -40) f.x += W + 80; else if (f.x > W + 40) f.x -= W + 80;
      var s = f.size, px = f.x + Math.sin(f.ph) * f.amp;
      var gc = Math.round(px / COL), gh = (gc >= 0 && gc < ground.length) ? ground[gc] : 0;
      if (f.y + s * 0.25 >= H - gh) {
        if (px >= 0 && px <= W) settle(px, f.r);
        flakes[i] = newFlake(false); continue;
      }
      ctx.globalAlpha = f.o;
      if (f.spin) {
        ctx.setTransform(dpr, 0, 0, dpr, px * dpr, f.y * dpr);
        ctx.rotate(f.rot);
        ctx.drawImage(f.img, -s / 2, -s / 2, s, s);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      } else {
        ctx.drawImage(f.img, px - s / 2, f.y - s / 2, s, s);
      }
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
      sprite = makeDot();
      crystals = [makeCrystal(0), makeCrystal(1), makeCrystal(2)];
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

  // Stop drawing while the tab is hidden (saves battery)
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) stop(); else if (enabled) start();
  });

  function init() {
    addButton();
    if (enabled && !document.hidden) start();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
