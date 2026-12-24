/* Pop-up for the detail drawings ([data-lightbox]): a double click (or Enter, or a double tap) opens it.
   Zoom: the - / + buttons, the wheel, a pinch, a double click, or the - and + keys. Drag to move. Arrows go through the section and the plans of the same detail. */
(() => {
  const box = document.querySelector('.lightbox');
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

  function fit() {
    const W = el.stage.clientWidth - 48;
    const H = el.stage.clientHeight - 16;
    const w = Math.min(W, H * ratio);
    size = { w, h: w / ratio };
  }

  /* Zoom and keep the point (px, py), measured from the centre of the stage, where it is. */
  function zoomTo(next, px = 0, py = 0) {
    next = clamp(next, 1, MAX);
    x = px - (px - x) * (next / zoom);
    y = py - (py - y) * (next / zoom);
    zoom = next;
    draw();
  }

  function show(i) {
    index = i;
    const drawing = set[i];
    const panel = drawing.closest('[role="tabpanel"]');
    el.detail.textContent = document.getElementById(panel.getAttribute('aria-labelledby')).dataset.label;
    el.name.textContent = drawing.closest('figure').querySelector('figcaption').textContent.trim();
    const layers = [...drawing.querySelectorAll(':scope > img')].map((img) => ({ img, r: img.getBoundingClientRect() }));
    const left = Math.min(...layers.map((l) => l.r.left));
    const top = Math.min(...layers.map((l) => l.r.top));
    const w = Math.max(...layers.map((l) => l.r.right)) - left;
    const h = Math.max(...layers.map((l) => l.r.bottom)) - top;
    ratio = w / h;
    el.view.replaceChildren(...layers.map(({ img, r }) => {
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
    zoom = 1;
    x = y = 0;
    el.prev.disabled = i === 0;
    el.next.disabled = i === set.length - 1;
    fit();
    draw();
  }

  function open(drawing) {
    if (box.open) return;
    set = [...drawing.closest('[role="tabpanel"]').querySelectorAll('[data-lightbox]')];
    box.showModal();
    show(set.indexOf(drawing));
  }

  const step = (d) => { if (set[index + d]) show(index + d); };
  const fromCentre = (e) => {
    const r = el.stage.getBoundingClientRect();
    return [e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2];
  };

  let tap = { t: 0, on: null };
  document.querySelectorAll('[data-lightbox]').forEach((drawing) => {
    drawing.addEventListener('dblclick', () => open(drawing));
    drawing.addEventListener('click', (e) => {   // a double tap: not every phone sends dblclick
      if (e.pointerType === 'mouse') return;
      const now = performance.now();
      if (tap.on === drawing && now - tap.t < 350) open(drawing);
      tap = { t: now, on: drawing };
    });
    drawing.addEventListener('keydown', (e) => {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      e.preventDefault();
      open(drawing);
    });
  });

  el.close.addEventListener('click', () => box.close());
  el.prev.addEventListener('click', () => step(-1));
  el.next.addEventListener('click', () => step(1));
  el.in.addEventListener('click', () => zoomTo(zoom * STEP));
  el.out.addEventListener('click', () => zoomTo(zoom / STEP));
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
  });

  box.addEventListener('wheel', (e) => {
    e.preventDefault();
    if (el.stage.contains(e.target)) zoomTo(zoom * Math.exp(-clamp(e.deltaY, -120, 120) * 0.0022), ...fromCentre(e));
  }, { passive: false });

  const pointers = new Map();
  let lastTap = 0;
  const toggle = (e) => (zoom > 1.01 ? zoomTo(1) : zoomTo(2.5, ...fromCentre(e)));
  el.stage.addEventListener('dblclick', (e) => { if (performance.now() - lastTap > 700) toggle(e); });
  el.stage.addEventListener('pointerdown', (e) => {
    if (e.button) return;
    el.stage.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { p: fromCentre(e), start: fromCentre(e) });
    el.stage.classList.add('is-panning');
  });
  el.stage.addEventListener('pointermove', (e) => {
    const me = pointers.get(e.pointerId);
    if (!me) return;
    const now = fromCentre(e);
    const other = [...pointers.entries()].find(([id]) => id !== e.pointerId)?.[1];
    if (other) {
      const d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]) || 1;
      zoomTo(zoom * (d(now, other.p) / d(me.p, other.p)), (now[0] + other.p[0]) / 2, (now[1] + other.p[1]) / 2);
      x += (now[0] - me.p[0]) / 2;
      y += (now[1] - me.p[1]) / 2;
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
    if (e.type !== 'pointerup' || !me || e.pointerType === 'mouse' || pointers.size) return;
    if (Math.hypot(me.p[0] - me.start[0], me.p[1] - me.start[1]) > 10) { single = 0; return; }
    const now = performance.now();
    if (now - single < 350) { lastTap = now; single = 0; toggle(e); } else single = now;
  };
  el.stage.addEventListener('pointerup', up);
  el.stage.addEventListener('pointercancel', up);
  box.addEventListener('close', () => pointers.clear());
  addEventListener('resize', () => { if (box.open) { fit(); draw(); } });
})();
