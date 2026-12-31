/* Works page: a vertical carousel of projects.
   One scroll (wheel, swipe or arrow keys) moves one project. It stops at the end, where the footer is. A click on the project at the top opens it (js/site.js does the page change), a click on the one below brings it up (on a phone it opens too). Its frame grows
   to the full hero, the 50% goes away and the title turns white. On the way back the same thing runs backwards. */
site.module((page, signal) => {
  const root = page.querySelector('.work');
  if (!root) return;
  const items = [...root.querySelectorAll('.work__item')];
  const end = root.querySelector('.work__end');   // the footer, after the last project
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const phone = matchMedia('(max-width: 767px)');

  let pos = 0;
  let frame = 0;
  let busy = false;
  let opening = null;   // the project and its two states, while a project opens or closes

  let step = 1;
  // As far as the page goes: the bottom of the footer at the bottom of the screen. Counted in projects, like pos.
  const last = () => Math.max(0, (end.offsetTop + end.offsetHeight - root.clientHeight) / step);
  const clamp = (p) => Math.max(0, Math.min(last(), p));
  const after = (p, d) => clamp(d > 0 ? Math.floor(p + 0.01) + 1 : Math.ceil(p - 0.01) - 1);   // one project on, or back
  function measure() {
    const probe = document.createElement('div');
    probe.style.cssText = 'position:absolute;visibility:hidden;height:calc(var(--card) + var(--card-gap))';
    root.append(probe);
    step = probe.getBoundingClientRect().height;
    probe.remove();
  }

  function draw() {
    const move = (el, slot, pushed) => {
      const push = opening ? opening.shift + (pushed ? opening.extra : 0) : 0;
      const y = Math.round((slot * step + push) * devicePixelRatio) / devicePixelRatio;      // whole screen pixels keep the title sharp and still
      el.style.transform = y ? `translate3d(0, ${y}px, 0)` : 'none';
    };
    items.forEach((item, i) => move(item, i - pos, i - pos > 0.01 && item !== opening?.item));
    move(end, -pos, true);
  }

  const out = (t) => 1 - (1 - t) ** 3;     // at full speed from the first moment, then settles

  const outSoft = (t) => 1 - (1 - t) ** 2; // on a big screen: the same start with less rush, and no slow end

  function run(ms, tick, curve = out) {
    cancelAnimationFrame(frame);
    busy = true;
    return new Promise((done) => {
      let t0 = 0;
      const go = (now) => {
        t0 = t0 || now - 16;               // moves in the very first frame
        const t = still.matches ? 1 : Math.min(1, Math.max(0, now - t0) / ms);
        tick(curve(t));
        if (t < 1) frame = requestAnimationFrame(go);
        else { busy = false; done(); }
      };
      frame = requestAnimationFrame(go);
    });
  }

  function moveTo(to, ms = phone.matches ? 520 : 800) {
    const from = pos;
    return run(ms, (e) => { pos = from + (to - from) * e; draw(); }, phone.matches ? out : outSoft).then(() => { pos = to; draw(); });
  }
  const next = (d) => {
    if (busy || opening) return;
    const to = after(pos, d);
    if (Math.abs(to - pos) > 0.001) moveTo(to);   // at either end nothing moves
  };

  /* Wheel. A trackpad keeps sending smaller and smaller steps after the fingers left; those must not turn another project. */
  let lastTime = 0;
  let lastSize = 0;
  let turned = 0;
  addEventListener('wheel', (e) => {
    if (e.ctrlKey) return;
    e.preventDefault();
    const size = Math.abs(e.deltaY) * (e.deltaMode ? 40 : 1);
    const fresh = e.timeStamp - lastTime > 160 || size > lastSize * 1.5 || (size >= 80 && size >= lastSize && e.timeStamp - turned > 700);   // the last one is a mouse that keeps turning
    lastTime = e.timeStamp;
    lastSize = size;
    if (busy || opening || !fresh || size < 4) return;
    turned = e.timeStamp;
    next(Math.sign(e.deltaY));
  }, { passive: false, signal });

  /* Touch: the projects follow the finger, then settle on the nearest one. */
  let touch = null;
  root.addEventListener('touchstart', (e) => {
    if (busy || opening || e.touches.length > 1) return;
    touch = { y: e.touches[0].clientY, from: pos, t: e.timeStamp, d: 0 };
  }, { passive: true });
  root.addEventListener('touchmove', (e) => {
    if (e.touches.length > 1) return;
    e.preventDefault();
    if (!touch) return;
    const d = touch.y - e.touches[0].clientY;
    touch.v = Math.abs(d - touch.d) / Math.max(1, e.timeStamp - (touch.last || touch.t));   // px in a ms, now
    touch.last = e.timeStamp;
    touch.d = d;
    pos = clamp(touch.from + Math.max(-1, Math.min(1, touch.d / step)));
    draw();
  }, { passive: false });
  const release = (e) => {
    if (!touch) return;
    const { d, from, t, v = 0 } = touch;
    touch = null;
    if (!d) return;
    const speed = Math.abs(d) / Math.max(1, e.timeStamp - t);         // px in a ms
    const to = (speed > 0.35 && Math.abs(d) > 24) || Math.abs(d) > step / 4 ? after(from, Math.sign(d)) : from;
    moveTo(to, Math.min(420, Math.max(200, (3 * Math.abs(to - pos) * step) / Math.max(0.1, v))));   // goes on at the speed of the finger
  };
  root.addEventListener('touchend', release);
  root.addEventListener('touchcancel', release);

  addEventListener('keydown', (e) => {
    const d = { ArrowDown: 1, PageDown: 1, ' ': 1, ArrowUp: -1, PageUp: -1 }[e.key];
    if (!d || e.target.closest('button')) return;
    e.preventDefault();
    next(d);
  }, { signal });
  root.addEventListener('focusin', (e) => {   // Tab to a project brings it to the top, Tab to the footer goes to the end
    if (!e.target.matches(':focus-visible') || opening) return;
    root.scrollTop = 0;
    const item = e.target.closest('.work__item');
    const to = item ? clamp(items.indexOf(item)) : last();
    if (Math.abs(to - pos) > 0.001) moveTo(to, 600);
  });

  /* Opening and closing, driven by js/site.js: pick a project, then open(k) from 0 (as on this page) to 1 (as on the project page). */
  const place = (hero) => {                // the frame, and where the photo sits in it
    const h = hero.getBoundingClientRect();
    const p = hero.querySelector('img').getBoundingClientRect();
    return { ink: parseInt(getComputedStyle(hero.querySelector('.hero__title')).color.match(/\d+/)[0], 10), height: h.height, left: p.left - h.left, top: p.top - h.top, width: p.width };
  };
  function pick(path, atTop = false) {
    cancelAnimationFrame(frame);
    busy = false;
    touch = null;
    let item = picked && site.clean(picked.querySelector('a').pathname) === path ? picked : null;
    if (!item) item = items.find((i) => i.querySelector('a') && site.clean(i.querySelector('a').pathname) === path) || items[0];
    if (atTop) pos = clamp(items.indexOf(item));
    const hero = item.querySelector('.hero');
    const probe = hero.cloneNode(true);    // outside .work it looks as it does on the project page
    probe.style.cssText = 'position:absolute;left:0;right:0;top:0;visibility:hidden';
    document.body.append(probe);
    opening = { item, hero, photo: hero.querySelector('img'), title: hero.querySelector('.hero__title'), from: pos, slot: items.indexOf(item) - pos, a: place(hero), b: place(probe), extra: 0, shift: 0 };
    probe.remove();
  }
  function open(k, shift = 0) {
    const o = opening;
    const at = (key) => o.a[key] + (o.b[key] - o.a[key]) * k;
    pos = o.from + o.slot * k;
    o.extra = at('height') - o.a.height;
    o.shift = shift;
    o.hero.style.height = `${at('height')}px`;
    if (Math.abs(o.a.width - o.b.width) > 1) ['left', 'top', 'width'].forEach((key) => { o.photo.style[key] = `${at(key)}px`; });   // phone: from close up to the whole photo
    o.photo.style.opacity = 0.5 + 0.5 * k;
    const c = Math.round(at('ink'));          // the title turns white on a computer and stays black on a phone
    o.title.style.color = `rgb(${c} ${c} ${c})`;
    items.forEach((i) => { if (i !== o.item) i.style.opacity = Math.max(0, 1 - k * 1.6); });   // gone before the page text comes, back after it left
    end.style.opacity = items.find((i) => i !== o.item).style.opacity;
    draw();
  }
  function done() {
    opening = null;
    pos = clamp(pos);
    end.style.opacity = '';
    items.forEach((i) => {
      const p = i.querySelector('img').style;
      i.style.opacity = i.querySelector('.hero').style.height = i.querySelector('.hero__title').style.color = '';
      p.opacity = p.left = p.top = p.width = '';
    });
    draw();
  }
  let picked = null;                      // the very copy that was clicked, which is not always the first one with this address
  root.addEventListener('click', (e) => {
    const item = e.target.closest('.work__item');
    if (!item || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (!item.querySelector('a')) return;                 // coming soon: nothing to open
    const box = item.getBoundingClientRect();
    const to = clamp(items.indexOf(item));
    const cut = box.top < root.querySelector('.work__item').offsetTop - 1 || box.bottom > innerHeight + 1;
    const lift = cut && Math.abs(to - pos) > 0.001 && !phone.matches;   // on a phone the next project is almost whole, so it opens from where it is
    if (busy || opening || lift) e.preventDefault();      // js/site.js leaves a prevented click alone
    if (!busy && !opening && lift) moveTo(to);            // a project that is half out of view only comes up, like a scroll
    else picked = item;
  }, true);
  root.reel = { pick, open, done };

  addEventListener('resize', () => { measure(); pos = clamp(pos); draw(); }, { signal });
  measure();
  draw();
});
