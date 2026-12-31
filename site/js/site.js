/* Moving between the works page and a project happens inside one page, without loading a new one, so the photo never leaves the screen.
   Every page is still a real page with its own address: opened directly, or without JavaScript, it works as usual.
   The other scripts register with site.module(fn). fn(main, signal) sets up the content it gets; signal ends its window listeners when the content goes. */
const site = (() => {
  const modules = [];
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const html = document.documentElement;
  const header = document.querySelector('.site-header');
  const trail = document.querySelector('.site-header__trail');
  const isOurs = (path) => path === '/' || path.startsWith('/work/');
  const clean = (path) => path.replace(/\.html$/, '');
  const pages = new Map();      // path -> Promise<Document>
  const warm = [];              // photos kept decoded, so they are there the moment they are needed
  let life = null;
  let here = clean(location.pathname);
  let moving = false;
  let queued = null;            // a link that was pressed in the middle of a move

  function start(main) {
    life = new AbortController();
    modules.forEach((fn) => fn(main, life.signal));
  }

  function load(path) {
    if (!pages.has(path)) {
      const p = fetch(path).then((r) => {
        if (!r.ok) throw new Error(r.status);
        return r.text();
      }).then((t) => new DOMParser().parseFromString(t, 'text/html'));
      p.catch(() => pages.delete(path));
      pages.set(path, p);
    }
    return pages.get(path);
  }

  /* While nothing happens: fetch the pages one click away, and the hero photos in them. */
  function prepare() {
    const links = [...document.querySelectorAll(here === '/' ? 'a.work__link' : '.next-project a')].map((a) => clean(a.pathname));
    const paths = [...new Set(here === '/' ? links : ['/', ...links])];
    paths.forEach((path) => load(path).then((doc) => {
      doc.querySelectorAll('.hero picture').forEach((pic) => {
        const copy = document.importNode(pic, true);
        warm.push(copy);
        copy.querySelector('img').decode().catch(() => {});
      });
    }).catch(() => {}));
  }

  /* ---- small animation helpers ---- */
  const ease = (t) => (t < 0.5 ? 4 * t ** 3 : 1 - ((-2 * t + 2) ** 3) / 2);
  function run(ms, tick) {
    return new Promise((done) => {
      const t0 = performance.now();
      const go = (now) => {
        const t = still.matches ? 1 : Math.min(1, Math.max(0, now - t0) / ms);
        tick(ease(t));
        if (t < 1) requestAnimationFrame(go); else done();
      };
      requestAnimationFrame(go);
    });
  }
  const painted = () => new Promise((r) => { requestAnimationFrame(() => requestAnimationFrame(r)); });
  const ready = (main) => Promise.race([
    Promise.all([...main.querySelectorAll('.hero img')].slice(0, 2).map((i) => i.decode().catch(() => {}))),
    new Promise((r) => { setTimeout(r, 1500); }),
  ]);

  function head(doc) {
    document.title = doc.title;
    ['meta[name="description"]', 'link[rel="canonical"]'].forEach((q) => {
      const now = document.querySelector(q);
      const then = doc.querySelector(q);
      if (now && then) now.replaceWith(document.importNode(then, true));
      else if (now) now.remove();
      else if (then) document.head.append(document.importNode(then, true));
    });
  }

  const extras = () => [...trail.children].slice(1);
  function addCrumb(doc) {
    [...doc.querySelector('.site-header__trail').children].slice(1).forEach((n) => {
      const copy = document.importNode(n, true);
      copy.style.opacity = 0;
      trail.append(copy);
    });
  }
  const crumbOpacity = (v) => extras().forEach((n) => { n.style.opacity = v; });

  /* Works page -> project: the frame grows, then the project page is put in place under it and the frame is let go. */
  async function openProject(path) {
    const old = document.querySelector('main');
    const reel = old.querySelector('.work').reel;
    const doc = await load(path);
    addCrumb(doc);
    reel.pick(path);
    await run(900, (k) => { reel.open(k); crumbOpacity(k); });

    const main = document.importNode(doc.querySelector('main'), true);
    main.classList.add('is-arriving');
    old.classList.add('is-leaving');
    old.after(main);
    html.classList.remove('page-work');
    scrollTo(0, 0);
    head(doc);
    life.abort();
    start(main);
    await ready(main);
    await painted();
    old.remove();
    extras().forEach((n) => { n.style.opacity = ''; });
    return main;
  }

  /* Project -> works page: the same way back. If the hero is out of sight, a fade. */
  async function closeProject(path) {
    const old = document.querySelector('main');
    const from = here;
    const doc = await load(path);
    const hero = old.querySelector('.hero').getBoundingClientRect();
    const glide = hero.bottom > innerHeight * 0.25;
    const y = scrollY;
    const main = document.importNode(doc.querySelector('main'), true);

    if (!glide) await run(350, (k) => { old.style.opacity = 1 - k; });

    main.style.visibility = 'hidden';
    old.before(main);
    await ready(main);
    Object.assign(old.style, { position: 'fixed', top: 0, left: 0, right: 0, pointerEvents: 'none' });
    old.style.top = `${hero.top - old.querySelector('.hero').getBoundingClientRect().top}px`;   // exactly where it was
    main.classList.add('is-returning');
    html.classList.add('page-work');
    scrollTo(0, 0);
    head(doc);
    life.abort();
    start(main);
    const reel = main.querySelector('.work').reel;
    reel.pick(from, true);     // back to the project we came from
    if (glide) {
      const set = (k) => {
        const shift = -y * (1 - k);
        reel.open(1 - k, shift);
        header.style.top = shift ? `${shift}px` : '';        // not a transform: that would trap the mobile menu inside the header
        old.style.opacity = Math.max(0, 1 - k * 2.5);
        crumbOpacity(1 - k);
      };
      set(0);
      main.style.visibility = '';
      await painted();
      old.querySelector('.hero').style.visibility = 'hidden';   // the frame of the works page covers it now
      await run(900, set);
    } else {
      old.style.visibility = 'hidden';
      reel.open(0);
      main.style.opacity = 0;
      header.style.opacity = 0;
      main.style.visibility = '';
      extras().forEach((n) => n.remove());
      await run(500, (k) => { main.style.opacity = k; header.style.opacity = k; });
    }
    old.remove();
    extras().forEach((n) => n.remove());
    header.removeAttribute('style');
    main.removeAttribute('style');
    main.classList.remove('is-returning');
    reel.done();
    return main;
  }

  /* Project -> the next project: one fades out, the other fades in from its top. */
  async function swapProject(path) {
    const old = document.querySelector('main');
    const doc = await load(path);
    const main = document.importNode(doc.querySelector('main'), true);
    await run(300, (k) => { old.style.opacity = 1 - k; crumbOpacity(1 - k); });
    extras().forEach((n) => n.remove());
    addCrumb(doc);
    main.style.opacity = 0;
    old.replaceWith(main);
    scrollTo(0, 0);
    head(doc);
    life.abort();
    start(main);
    await ready(main);
    await run(350, (k) => { main.style.opacity = k; crumbOpacity(k); });
    main.removeAttribute('style');
    extras().forEach((n) => { n.style.opacity = ''; });
    return main;
  }

  async function go(path, push) {
    if (moving) { queued = path; return; }
    if (path === here) return;
    moving = true;
    try {
      const move = path === '/' ? closeProject : here === '/' ? openProject : swapProject;
      const main = await move(path);
      here = path;
      if (push) history.pushState(null, '', path);
      main.tabIndex = -1;
      main.focus({ preventScroll: true });
      prepare();
    } catch {
      location.href = path;
    } finally {
      moving = false;
    }
    const wish = queued;
    queued = null;
    if (wish && wish !== here) { go(wish, true); return; }
    const now = clean(location.pathname);      // Back was pressed in the middle of a move
    if (now !== here && isOurs(now)) go(now, false);
  }

  document.addEventListener('click', (e) => {
    const a = e.target.closest('a');
    if (!a || a.origin !== location.origin || a.target || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const path = clean(a.pathname);
    if (!isOurs(path) || !isOurs(here) || a.hash) return;
    e.preventDefault();
    history.scrollRestoration = 'manual';
    go(path, true);
  });
  addEventListener('popstate', () => {
    const path = clean(location.pathname);
    if (isOurs(path)) go(path, false); else location.reload();
  });

  document.addEventListener('gesturestart', (e) => e.preventDefault());   // iPhone ignores the no-zoom of the viewport tag
  addEventListener('resize', () => html.style.setProperty('--dp', `${1 / (devicePixelRatio || 1)}px`));

  document.addEventListener('DOMContentLoaded', () => {
    start(document.querySelector('main'));
    (window.requestIdleCallback || ((fn) => setTimeout(fn, 800)))(prepare);
  });

  return { module(fn) { modules.push(fn); }, clean };
})();
