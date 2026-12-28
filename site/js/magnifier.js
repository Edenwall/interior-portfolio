/* Round magnifier for every [data-magnify] drawing. With a mouse it follows the pointer; on touch a tap opens it and a tap outside closes it.
   It shows the image that is already on the page at once, then swaps in the full-size file (data-zoom-src) when that has loaded. */
site.module((page, signal) => {
  const drawings = [...page.querySelectorAll('[data-magnify]')];
  if (!drawings.length) return;

  const lens = document.createElement('div');
  lens.className = 'magnifier';
  lens.setAttribute('aria-hidden', 'true');
  const view = lens.appendChild(document.createElement('div'));
  view.className = 'magnifier__view';
  let active = null;
  let last = null;

  const zoom = () => (matchMedia('(max-width: 767px)').matches ? 3 : 2);

  function open(drawing) {
    active = drawing;
    drawing.append(lens);
    const box = drawing.getBoundingClientRect();
    const z = zoom();
    view.replaceChildren(...[...drawing.querySelectorAll(':scope > img, :scope > picture > img')].map((img) => {
      const r = img.getBoundingClientRect();
      const copy = new Image();
      copy.alt = '';
      copy.style.cssText = `left:${(r.left - box.left) * z}px;top:${(r.top - box.top) * z}px;width:${r.width * z}px`;
      copy.src = img.currentSrc || img.src;
      if (img.dataset.zoomSrc) {
        const full = new Image();
        full.src = img.dataset.zoomSrc;
        full.decode().then(() => { copy.src = full.src; }).catch(() => {});
      }
      return copy;
    }));
    lens.offsetWidth;   // start the transition from the closed state
    lens.classList.add('is-on');
  }

  function move(x, y) {
    last = [x, y];
    const box = active.getBoundingClientRect();
    const px = x - box.left;
    const py = y - box.top;
    const half = lens.offsetWidth / 2;
    const z = zoom();
    lens.style.translate = `${px - half}px ${py - half}px`;
    view.style.transform = `translate(${lens.clientWidth / 2 - px * z}px, ${lens.clientHeight / 2 - py * z}px)`;
  }

  function close() {
    lens.classList.remove('is-on');
    active = null;
  }

  drawings.forEach((drawing) => {
    drawing.addEventListener('pointerenter', (e) => {
      if (e.pointerType !== 'mouse') return;
      open(drawing);
      move(e.clientX, e.clientY);
    });
    drawing.addEventListener('pointermove', (e) => {
      if (e.pointerType === 'mouse' && active === drawing) move(e.clientX, e.clientY);
    });
    drawing.addEventListener('pointerleave', (e) => {
      if (e.pointerType === 'mouse') close();
    });
  });

  document.addEventListener('click', (e) => {
    if (e.pointerType === 'mouse') return;
    const drawing = e.target.closest('[data-magnify]');
    if (!drawing) { if (active) close(); return; }
    if (active !== drawing) open(drawing);
    move(e.clientX, e.clientY);
  }, { signal });
  // The page can scroll under a still mouse: keep the lens on the pointer, and close it when the drawing has moved away.
  addEventListener('scroll', () => {
    if (!active || !last || !matchMedia('(hover: hover)').matches) return;
    const r = active.getBoundingClientRect();
    if (last[0] < r.left || last[0] > r.right || last[1] < r.top || last[1] > r.bottom) close();
    else move(...last);
  }, { passive: true, signal });
  addEventListener('resize', () => active && close(), { signal });
});
