// A small easter egg in the footer: each click on the ex libris plays the next of four animations.
(() => {
    const el = document.querySelector('.ex-libris');
    if (!el || !el.animate) return;
    const art = el.querySelector('.xl-art');
    const bird = el.querySelector('.xl-bird');
    const patch = el.querySelector('.xl-patch');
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
        const falls = [];
        for (let i = 0; i < 18; i++) {
            const s = document.createElement('span');
            s.className = 'xl-seed';
            el.appendChild(s);
            const dx = (Math.random() - 0.5) * 90, up = 10 + Math.random() * 22, dy = 70 + Math.random() * 50;
            const a = s.animate([
                { transform: 'translate(0, 0) scale(0.4)', opacity: 0 },
                { transform: `translate(${dx * 0.35}px, ${-up}px) scale(1)`, opacity: 1, offset: 0.25 },
                { transform: `translate(${dx}px, ${dy}px) scale(0.8)`, opacity: 0 }
            ], { duration: 1700 + Math.random() * 700, delay: 250 + Math.random() * 250, easing: 'cubic-bezier(.3, .1, .6, 1)', fill: 'backwards' });
            falls.push(a.finished.then(() => s.remove()));
        }
        return Promise.all([shake, ...falls]);
    }

    // 4. A couple of leaves come loose from the branches and drift down.
    const LEAF = '<svg viewBox="0 0 24 24"><path d="M3 21c0-9 6-16 18-18-1 12-8 18-18 18z"/><path d="M3 21C8 15 12 11 17 7"/></svg>';
    function leaves() {
        const sway = art.animate([
            { transform: 'rotate(0)' }, { transform: 'rotate(-1.5deg)' }, { transform: 'rotate(1deg)' }, { transform: 'rotate(0)' }
        ], { duration: 700, easing: 'ease-in-out' }).finished;
        const spots = [[45, 9], [47, 31], [58, 33]];
        const falls = spots.map(([x, y], i) => {
            const l = document.createElement('span');
            l.className = 'xl-leaf';
            l.innerHTML = LEAF;
            l.style.left = x + '%'; l.style.top = y + '%';
            el.appendChild(l);
            const d = Math.random() < 0.5 ? -1 : 1, r0 = Math.random() * 60 - 30;
            const a = l.animate([
                { transform: `translate(0, 0) rotate(${r0}deg)`, opacity: 0 },
                { transform: `translate(${d * 6}px, 8px) rotate(${r0 + d * 25}deg)`, opacity: 1, offset: 0.12 },
                { transform: `translate(${-d * 14}px, 35px) rotate(${r0 - d * 20}deg)`, offset: 0.35 },
                { transform: `translate(${d * 16}px, 65px) rotate(${r0 + d * 30}deg)`, offset: 0.6 },
                { transform: `translate(${-d * 8}px, 95px) rotate(${r0 - d * 10}deg)`, opacity: 0.8, offset: 0.82 },
                { transform: `translate(${d * 4}px, 120px) rotate(${r0 + d * 15}deg)`, opacity: 0 }
            ], { duration: 3600 + Math.random() * 800, delay: 300 + i * 450, easing: 'ease-in-out', fill: 'backwards' });
            return a.finished.then(() => l.remove());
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
        play().finally(() => { busy = false; });
    });
})();
