// Site behaviour: pinned header, publication tabs + search, and the ex libris easter egg.

// ---------- Pinned header ----------
// At the top it looks as designed; once the page scrolls it gets a thin rule.
// On phones it tucks away while scrolling down and comes back on the way up.
(() => {
    const bar = document.querySelector('.hdr-bar');
    if (!bar) return;
    const phone = matchMedia('(max-width: 720px)');
    let lastY = scrollY, ticking = false;
    function update() {
        ticking = false;
        const y = scrollY;
        bar.classList.toggle('scrolled', y > 4);
        if (phone.matches && y > bar.offsetHeight + 40) {
            if (y > lastY + 6) bar.classList.add('tucked');
            else if (y < lastY - 6) bar.classList.remove('tucked');
        } else {
            bar.classList.remove('tucked');
        }
        if (Math.abs(y - lastY) > 6) lastY = y;
    }
    addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    // keyboard users tabbing into a tucked header should see it
    bar.addEventListener('focusin', () => bar.classList.remove('tucked'));
    update();
})();

// ---------- Publications: category tabs and search ----------
// Without JavaScript every category is listed with its heading; this turns that into tabs.
(() => {
    const root = document.querySelector('.pcats');
    if (!root) return;
    const tabs = [...document.querySelectorAll('.tabs .tab')];
    const cats = [...root.querySelectorAll('.pcat')];
    const input = document.querySelector('.search input');
    const none = document.querySelector('.nohits');
    let current = root.dataset.default;

    const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-֑ͯ-ׇ]/g, '');
    const items = [...root.querySelectorAll('.pub')].map((li) => ({ li, text: norm(li.textContent) }));

    function render() {
        const q = norm((input && input.value || '').trim());
        tabs.forEach((b) => {
            const on = !q && b.dataset.cat === current;
            b.classList.toggle('on', on);
            b.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        if (q) {
            const words = q.split(/\s+/);
            let hits = 0;
            items.forEach(({ li, text }) => {
                const hit = words.every((w) => text.includes(w));
                li.hidden = !hit;
                if (hit) hits++;
            });
            cats.forEach((c) => { c.hidden = !c.querySelector('.pub:not([hidden])'); });
            if (none) none.hidden = hits > 0;
        } else {
            items.forEach(({ li }) => { li.hidden = false; });
            cats.forEach((c) => { c.hidden = c.id !== current; });
            if (none) none.hidden = true;
        }
    }

    tabs.forEach((b) => b.addEventListener('click', () => {
        current = b.dataset.cat;
        if (input) input.value = '';
        render();
    }));
    if (input) input.addEventListener('input', render);

    // links like #cat-books (from elsewhere) open that tab
    function fromHash() {
        const id = decodeURIComponent(location.hash.slice(1));
        if (cats.some((c) => c.id === id)) { current = id; if (input) input.value = ''; render(); }
    }
    addEventListener('hashchange', fromHash);
    render();
    fromHash();
})();

// ---------- Ex libris: each click plays the next of four animations ----------
(() => {
    const el = document.querySelector('.ex-libris');
    if (!el || !el.animate) return;
    const art = el.querySelector('.xl-art');
    const bird = el.querySelector('.xl-bird');
    const patch = el.querySelector('.xl-patch');
    const seedEls = [...el.querySelectorAll('.xl-seed')];
    const leafEls = [...el.querySelectorAll('.xl-leaf')];
    const reduce = matchMedia('(prefers-reduced-motion: reduce)');
    let step = 0, busy = false;
    const acts = [fly, spin, seeds, leaves];

    // 1. The hummingbird hovers, darts off, turns around and comes back to its flower.
    function fly() {
        el.classList.add('flying');
        const f = 'scaleX(-1)';
        const a = bird.animate([
            { transform: 'translate(0, 0)' },
            { transform: 'translate(2px, -4px)', offset: 0.06 },
            { transform: 'translate(-1px, -1px)', offset: 0.11 },
            { transform: 'translate(2px, -5px)', offset: 0.16 },
            { transform: 'translate(-60px, -70px) rotate(-10deg)', offset: 0.32 },
            { transform: 'translate(-150px, -55px) rotate(-14deg)', offset: 0.46 },
            { transform: `translate(-175px, -20px) rotate(-6deg) ${f}`, offset: 0.54 },
            { transform: `translate(-110px, 25px) rotate(6deg) ${f}`, offset: 0.66 },
            { transform: `translate(25px, 0px) rotate(4deg) ${f}`, offset: 0.8 },
            { transform: 'translate(18px, -8px)', offset: 0.86 },
            { transform: 'translate(4px, -3px)', offset: 0.93 },
            { transform: 'translate(0, 0)' }
        ], { duration: 4200, easing: 'ease-in-out' });
        // the stretch of the diamond's edge hidden behind the bird shows only while the bird is away
        patch.animate([
            { opacity: 0 }, { opacity: 0, offset: 0.2 }, { opacity: 1, offset: 0.28 },
            { opacity: 1, offset: 0.74 }, { opacity: 0, offset: 0.82 }, { opacity: 0 }
        ], { duration: 4200 });
        return a.finished.then(() => el.classList.remove('flying'));
    }

    // 2. The diamond turns once around, with a little overshoot.
    function spin() {
        return art.animate([{ transform: 'rotate(0)' }, { transform: 'rotate(360deg)' }],
            { duration: 2000, easing: 'cubic-bezier(.6, -0.25, .24, 1.25)' }).finished;
    }

    // 3. The open pomegranate shakes and spills its seeds.
    function seeds() {
        const shake = art.animate([
            { transform: 'rotate(0)' }, { transform: 'rotate(-3deg)' }, { transform: 'rotate(3deg)' },
            { transform: 'rotate(-2deg)' }, { transform: 'rotate(0)' }
        ], { duration: 450, easing: 'ease-in-out' }).finished;
        const falls = seedEls.map((s) => {
            const dx = (Math.random() - 0.5) * 90, up = 10 + Math.random() * 22, dy = 70 + Math.random() * 50;
            return s.animate([
                { transform: 'translate(0, 0) scale(0.4)', opacity: 0 },
                { transform: `translate(${dx * 0.35}px, ${-up}px) scale(1)`, opacity: 1, offset: 0.25 },
                { transform: `translate(${dx}px, ${dy}px) scale(0.8)`, opacity: 0 }
            ], { duration: 1700 + Math.random() * 700, delay: 250 + Math.random() * 250, easing: 'cubic-bezier(.3, .1, .6, 1)', fill: 'backwards' }).finished;
        });
        return Promise.all([shake, ...falls]);
    }

    // 4. A few leaves come loose from the branches and drift down.
    function leaves() {
        const sway = art.animate([
            { transform: 'rotate(0)' }, { transform: 'rotate(-1.5deg)' }, { transform: 'rotate(1deg)' }, { transform: 'rotate(0)' }
        ], { duration: 700, easing: 'ease-in-out' }).finished;
        const falls = leafEls.map((l, i) => {
            const d = Math.random() < 0.5 ? -1 : 1, r0 = Math.random() * 60 - 30;
            return l.animate([
                { transform: `translate(0, 0) rotate(${r0}deg)`, opacity: 0 },
                { transform: `translate(${d * 6}px, 8px) rotate(${r0 + d * 25}deg)`, opacity: 1, offset: 0.12 },
                { transform: `translate(${-d * 14}px, 35px) rotate(${r0 - d * 20}deg)`, opacity: 1, offset: 0.35 },
                { transform: `translate(${d * 16}px, 65px) rotate(${r0 + d * 30}deg)`, opacity: 1, offset: 0.6 },
                { transform: `translate(${-d * 8}px, 95px) rotate(${r0 - d * 10}deg)`, opacity: 0.8, offset: 0.82 },
                { transform: `translate(${d * 4}px, 120px) rotate(${r0 + d * 15}deg)`, opacity: 0 }
            ], { duration: 3600 + Math.random() * 800, delay: 300 + i * 450, easing: 'ease-in-out', fill: 'backwards' }).finished;
        });
        return Promise.all([sway, ...falls]);
    }

    // Reduced motion: just a soft pulse.
    function pulse() {
        return art.animate([{ opacity: 1 }, { opacity: 0.35 }, { opacity: 1 }], { duration: 700 }).finished;
    }

    el.addEventListener('click', () => {
        if (busy) return;
        busy = true;
        const play = reduce.matches ? pulse : acts[step];
        step = (step + 1) % acts.length;
        play().catch(() => {}).finally(() => { busy = false; });
    });
})();
