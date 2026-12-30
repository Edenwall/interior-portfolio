/* Pop-up for all the drawings of a project ([data-lightbox]), in the order of the page: plans, sections, details. The enlarge icon of a block, a double click,
   a double tap or Enter opens it; on a phone it takes the whole screen.
   Zoom: the - / + buttons, a pinch, a double click, or the - and + keys. Drag to move. The arrows, the arrow keys and a swipe go through all the drawings. */
site.module((page, signal) => {
  const box = page.querySelector('.lightbox');
  if (!box || !box.showModal) return;
  const el = Object.fromEntries([...box.querySelectorAll('[data-lb]')].map((n) => [n.dataset.lb, n]));
  const MAX = 6;
  const STEP = 1.5;
  let set = [];
  let index = 0;
  let size = { w: 1, h: 1 };   // of the drawing at 100%, which is the size that fits the pop-up
  let ratio = 1;
  let zoom = 1;
  let x = 0;                   // centre of the drawing, from the centre of the stage
  let y = 0;

  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

  function draw() {
    const W = el.stage.clientWidth;
    const H = el.stage.clientHeight;
    const w = size.w * zoom;
    const h = size.h * zoom;
    const mx = Math.max(0, (w - W) / 2 + 24);
    const my = Math.max(0, (h - H) / 2 + 24);
    x = w > W ? clamp(x, -mx, mx) : 0;
    y = h > H ? clamp(y, -my, my) : 0;
    el.view.style.cssText = `width:${w}px;height:${h}px;left:${(W - w) / 2 + x}px;top:${(H - h) / 2 + y}px`;
    el.level.textContent = `${Math.round(zoom * 100)}%`;
    el.out.disabled = zoom <= 1.001;
    el.in.disabled = zoom >= MAX - 0.001;
    el.stage.classList.toggle('can-pan', w > W || h > H);
  }

  const phone = matchMedia('(max-width: 767px)');
  const inset = () => (phone.matches ? 16 : 48);   // air at the sides at 100%

  /* The size at 100%. Drawings with the same data-scale (sections A and B) share one scale, so both get the height of the one that fills the width. */
  function fitted(drawing, r, W, H) {
    let h = Math.min(H, W / r);
    if (drawing.dataset.scale) {
      set.filter((d) => d.dataset.scale === drawing.dataset.scale).forEach((d) => {
        const img = d.querySelector('img');
        h = Math.min(h, (W * Number(img.getAttribute('height'))) / Number(img.getAttribute('width')));
      });
    }
    return { w: h * r, h };
  }

  function fit() {
    const W = el.stage.clientWidth - inset();
    const H = el.stage.clientHeight - 48;
    size = fitted(set[index], ratio, W, H);
  }

  /* Zoom and keep the point (px, py), measured from the centre of the stage, where it is. */
  function zoomTo(next, px = 0, py = 0) {
    next = clamp(next, 1, MAX);
    x = px - (px - x) * (next / zoom);
    y = py - (py - y) * (next / zoom);
    zoom = next;
    draw();
  }

  /* Copies a drawing with its layers into a view, and returns its proportions. */
  function fill(view, drawing) {
    const over = drawing.dataset.lightboxOver ? [...drawing.parentElement.querySelectorAll(drawing.dataset.lightboxOver)] : [];   // drawn once over all the tabs
    const layers = [...drawing.querySelectorAll(':scope > img, :scope > picture > img'), ...over].map((img) => ({ img, r: img.getBoundingClientRect() }));
    const left = Math.min(...layers.map((l) => l.r.left));
    const top = Math.min(...layers.map((l) => l.r.top));
    const w = Math.max(...layers.map((l) => l.r.right)) - left;
    const h = Math.max(...layers.map((l) => l.r.bottom)) - top;
    view.replaceChildren(...layers.map(({ img, r }) => {
      const copy = new Image();
      copy.alt = img.alt;
      copy.draggable = false;
      copy.style.cssText = `left:${((r.left - left) / w) * 100}%;top:${((r.top - top) / h) * 100}%;width:${(r.width / w) * 100}%`;
      copy.src = img.currentSrc || img.src;
      if (img.dataset.zoomSrc) {
        const full = new Image();
        full.src = img.dataset.zoomSrc;
        full.decode().then(() => { copy.src = full.src; }).catch(() => {});
      }
      return copy;
    }));
    return w / h;
  }

  const tabOf = (drawing) => { const p = drawing.closest('[role="tabpanel"]'); return p && document.getElementById(p.getAttribute('aria-labelledby')); };
  function name(i) {
    index = i;
    const drawing = set[i];
    el.detail.textContent = drawing.dataset.group || tabOf(drawing).dataset.label;
    el.name.textContent = drawing.dataset.name || drawing.closest('figure').querySelector('.t-label').textContent.trim();
    el.stage.parentElement.dataset.tone = drawing.dataset.tone || '';
    el.prev.disabled = i === 0;
    el.next.disabled = i === set.length - 1;
  }

  function show(i) {
    name(i);
    ratio = fill(el.view, set[i]);
    zoom = 1;
    x = y = 0;
    fit();
    draw();
  }

  /* Touch: the drawing follows the finger and the next one comes in beside it. */
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  let slide = null;            // { d, view, ratio } the neighbour that is coming in
  function side(d) {
    if (slide && slide.d === d) return;
    if (slide) slide.view.remove();
    slide = null;
    if (!set[index + d]) return;
    const view = el.view.cloneNode(false);
    view.removeAttribute('data-lb');
    el.stage.append(view);
    const r = fill(view, set[index + d]);
    const W = el.stage.clientWidth;
    const H = el.stage.clientHeight;
    const { w } = fitted(set[index + d], r, W - inset(), H - 48);
    view.style.cssText = `width:${w}px;height:${w / r}px;left:${(W - w) / 2 + d * W}px;top:${(H - w / r) / 2}px`;
    slide = { d, view, ratio: r };
  }
  const shift = (dx) => { el.view.style.transform = dx ? `translateX(${dx}px)` : ''; if (slide) slide.view.style.transform = `translateX(${dx}px)`; };
  let landing = null;
  function land(from, go) {    // to the neighbour, or back
    const done = slide && go ? slide : null;
    const to = done ? -done.d * el.stage.clientWidth : 0;
    if (done) name(index + done.d);
    const how = { duration: still.matches ? 0 : 260, easing: 'cubic-bezier(.2,.7,.3,1)', fill: 'forwards' };
    const both = [el.view, slide && slide.view].filter(Boolean);
    const runs = both.map((v) => v.animate({ transform: [`translateX(${from}px)`, `translateX(${to}px)`] }, how));
    const end = () => {
      if (landing !== end) return;
      landing = null;
      if (done) {              // the neighbour becomes the drawing on show
        el.view.replaceChildren(...done.view.childNodes);
        ratio = done.ratio;
        zoom = 1;
        x = y = 0;
        fit();
        draw();
      }
      shift(0);
      runs.forEach((a) => a.cancel());
      if (slide) slide.view.remove();
      slide = null;
    };
    landing = end;
    runs[0].finished.then(end, () => {});
  }

  function open(drawing) {
    if (box.open) return;
    set = [...page.querySelectorAll('[data-lightbox]')];
    box.showModal();
    show(set.indexOf(drawing));
  }

  const step = (d) => {
    if (landing) landing();
    if (!set[index + d]) return;
    if (!phone.matches) {
      show(index + d);
      if (!still.matches) el.view.animate({ opacity: [0, 1] }, { duration: 200, easing: 'ease-out' });
      return;
    }
    zoom = 1;
    x = y = 0;
    draw();
    side(d);
    land(0, true);
  };
  const ease = (fn) => {       // on a phone a change of zoom that is not a pinch glides
    if (landing) landing();
    if (phone.matches && !still.matches) {
      el.view.classList.add('is-easing');
      setTimeout(() => el.view.classList.remove('is-easing'), 260);
    }
    fn();
  };
  const fromCentre = (e) => {
    const r = el.stage.getBoundingClientRect();
    return [e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2];
  };

  page.querySelectorAll('[data-expand]').forEach((button) => button.addEventListener('click', () => {   // the first drawing of the block, or of the tab on show
    open([...button.closest('section').querySelectorAll('[data-lightbox]')].find((d) => !d.closest('[hidden]')));
  }));
  /* A double tap, read from the touches themselves: phones do not send dblclick or the second click reliably. It counts anywhere on the drawing, its label included. */
  let tap = null;
  page.querySelectorAll('[data-lightbox]').forEach((drawing) => {
    const area = drawing.closest('figure') || drawing;
    let from = null;
    area.addEventListener('touchstart', (e) => {
      const t = e.touches[0];
      from = e.touches.length === 1 ? { x: t.clientX, y: t.clientY, t: e.timeStamp } : null;
    }, { passive: true });
    area.addEventListener('touchend', (e) => {
      const p = e.changedTouches[0];
      if (!from || Math.hypot(p.clientX - from.x, p.clientY - from.y) > 12 || e.timeStamp - from.t > 400) { tap = null; return; }
      if (tap && tap.area === area && e.timeStamp - tap.t < 500) {
        if (e.cancelable) e.preventDefault();      // no click after it, on what has just opened
        tap = null;
        open(drawing);
      } else tap = { t: e.timeStamp, area };
    });
    drawing.addEventListener('dblclick', () => open(drawing));
    drawing.addEventListener('keydown', (e) => {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      e.preventDefault();
      open(drawing);
    });
  });

  el.close.addEventListener('click', () => box.close());
  el.prev.addEventListener('click', () => step(-1));
  el.next.addEventListener('click', () => step(1));
  el.in.addEventListener('click', () => ease(() => zoomTo(zoom * STEP)));
  el.out.addEventListener('click', () => ease(() => zoomTo(zoom / STEP)));
  box.addEventListener('click', (e) => { if (e.target === box) box.close(); });

  // On the document: a focused arrow that becomes disabled drops the focus out of the pop-up.
  document.addEventListener('keydown', (e) => {
    if (!box.open) return;
    const keys = {
      ArrowLeft: () => step(-1), ArrowRight: () => step(1),
      '+': () => zoomTo(zoom * STEP), '=': () => zoomTo(zoom * STEP), '-': () => zoomTo(zoom / STEP), 0: () => zoomTo(1),
      ArrowUp() {}, ArrowDown() {}, PageUp() {}, PageDown() {}, Home() {}, End() {},   // the page behind stays still
    };
    if (!keys[e.key] || e.ctrlKey || e.metaKey) return;
    e.preventDefault();
    keys[e.key]();
  }, { signal });

  // The wheel does not zoom, and does not scroll the page behind either.
  box.addEventListener('wheel', (e) => e.preventDefault(), { passive: false });

  const pointers = new Map();
  let lastTap = 0;
  const toggle = (e) => ease(() => (zoom > 1.01 ? zoomTo(1) : zoomTo(2.5, ...fromCentre(e))));
  let swipe = null;            // { x, t } a finger that moves sideways while the whole drawing is in view
  el.stage.addEventListener('dblclick', (e) => { if (performance.now() - lastTap > 700) toggle(e); });
  el.stage.addEventListener('pointerdown', (e) => {
    if (e.button) return;
    el.stage.setPointerCapture(e.pointerId);
    if (landing) landing();
    el.view.classList.remove('is-easing');
    if (swipe) { swipe = null; shift(0); if (slide) { slide.view.remove(); slide = null; } }   // a second finger: this is a pinch
    pointers.set(e.pointerId, { p: fromCentre(e), start: fromCentre(e) });
    el.stage.classList.add('is-panning');
  });
  el.stage.addEventListener('pointermove', (e) => {
    const me = pointers.get(e.pointerId);
    if (!me) return;
    const now = fromCentre(e);
    const other = [...pointers.entries()].find(([id]) => id !== e.pointerId)?.[1];
    if (other) {
      me.pinched = other.pinched = true;
      const d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]) || 1;
      zoomTo(zoom * (d(now, other.p) / d(me.p, other.p)), (now[0] + other.p[0]) / 2, (now[1] + other.p[1]) / 2);
      x += (now[0] - me.p[0]) / 2;
      y += (now[1] - me.p[1]) / 2;
    } else if (e.pointerType !== 'mouse' && zoom <= 1.01 && !me.pinched) {
      const dx = now[0] - me.start[0];
      if (!swipe && Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(now[1] - me.start[1])) swipe = { t: e.timeStamp, x0: dx };
      if (swipe) {
        const go = dx - swipe.x0;
        side(go < 0 ? 1 : -1);
        swipe.x = slide ? go : go / 3;     // nothing more on this side: it gives a little and comes back
        shift(swipe.x);
      }
      me.p = now;
      return;
    } else {
      x += now[0] - me.p[0];
      y += now[1] - me.p[1];
    }
    me.p = now;
    draw();
  });
  let single = 0;
  const up = (e) => {
    const me = pointers.get(e.pointerId);
    pointers.delete(e.pointerId);
    if (!pointers.size) el.stage.classList.remove('is-panning');
    if (swipe && !pointers.size) {
      const { x: dx = 0, t } = swipe;
      swipe = null;
      const fast = Math.abs(dx) / Math.max(1, e.timeStamp - t) > 0.3 && Math.abs(dx) > 20;
      land(dx, e.type === 'pointerup' && (fast || Math.abs(dx) > el.stage.clientWidth / 4));
      single = 0;
      return;
    }
    if (e.type !== 'pointerup' || !me || e.pointerType === 'mouse' || pointers.size) return;
    if (Math.hypot(me.p[0] - me.start[0], me.p[1] - me.start[1]) > 10) { single = 0; return; }
    const now = performance.now();
    if (now - single < 450) { lastTap = now; single = 0; toggle(e); } else single = now;
  };
  el.stage.addEventListener('pointerup', up);
  el.stage.addEventListener('pointercancel', up);
  box.addEventListener('close', () => {
    if (landing) landing();
    const tab = tabOf(set[index]);
    if (tab && tab.getAttribute('aria-selected') !== 'true') tab.click();   // the plan that was swiped to is the one on the page pointers.clear();
    swipe = null;
  });
  addEventListener('resize', () => { if (box.open) { fit(); draw(); } }, { signal });
});
