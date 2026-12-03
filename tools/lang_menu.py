"""The globe language menu shared by every page of the site."""

LANGS = [  # code, file, name in its own language, short label on the button
    ('en', 'index.html', 'English', 'EN'),
    ('he', 'he.html', 'עברית', 'HE'),
    ('de', 'de.html', 'Deutsch', 'DE'),
    ('ar', 'ar.html', 'العربية', 'AR'),
]

LABEL = {'en': 'Language', 'he': 'שפה', 'de': 'Sprache', 'ar': 'اللغة'}

GLOBE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/>'
         '<path d="M2.5 12h19"/><path d="M12 2.5c2.6 2.8 3.9 6 3.9 9.5s-1.3 6.7-3.9 9.5'
         'c-2.6-2.8-3.9-6-3.9-9.5s1.3-6.7 3.9-9.5z"/></svg>')


def menu_html(current, indent='        '):
    """The menu for the page written in `current`, as indented HTML."""
    name = next(n for c, f, n, s in LANGS if c == current)
    short = next(s for c, f, n, s in LANGS if c == current)
    items = []
    for c, f, n, s in LANGS:
        here = ' aria-current="page"' if c == current else ''
        items.append(f'{indent}        <li><a href="{f}" lang="{c}" hreflang="{c}"{here}>{n}</a></li>')
    return (f'{indent}<div class="lang-menu">\n'
            f'{indent}    <button type="button" class="lang-toggle" aria-expanded="false" aria-controls="lang-list" '
            f'aria-label="{LABEL[current]}: {name}">{GLOBE}<span class="lang-code">{short}</span></button>\n'
            f'{indent}    <ul class="lang-list" id="lang-list" hidden>\n'
            + '\n'.join(items) + '\n'
            f'{indent}    </ul>\n'
            f'{indent}</div>\n')


CSS = '''
        /* Globe language menu */
        .lang-menu { position: relative; align-self: center; margin-inline-start: 6px; }
        .lang-toggle { display: inline-flex; align-items: center; gap: 6px; background: none; border: 1px solid rgba(15, 23, 42, 0.2); border-radius: 999px; padding: 5px 11px 5px 9px; color: var(--primary); font: 600 0.72rem/1 'Inter', sans-serif; letter-spacing: 1px; cursor: pointer; transition: border-color 0.2s, color 0.2s; }
        .lang-toggle:hover, .lang-toggle[aria-expanded="true"] { border-color: var(--accent); color: var(--accent); }
        .lang-toggle:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
        .lang-toggle svg { width: 15px; height: 15px; fill: none; stroke: currentColor; stroke-width: 1.5; display: block; }
        .lang-list { position: absolute; top: calc(100% + 10px); inset-inline-end: 0; min-width: 160px; list-style: none; margin: 0; padding: 6px; background: #fff; border: 1px solid rgba(15, 23, 42, 0.08); border-radius: 6px; box-shadow: 0 14px 34px rgba(15, 23, 42, 0.14); z-index: 1100; }
        .lang-list[hidden] { display: none; }
        nav .lang-list a { display: flex; align-items: center; padding: 9px 12px; border-radius: 4px; text-transform: none; letter-spacing: 0; font-size: 0.92rem; font-weight: 500; color: var(--primary); white-space: nowrap; text-decoration: none; }
        nav .lang-list a::after { display: none; }
        nav .lang-list a:hover, nav .lang-list a:focus-visible { background: var(--sand); outline: none; }
        nav .lang-list a[aria-current="page"] { color: var(--accent); font-weight: 700; }
        nav .lang-list a[aria-current="page"]::before { content: '✓'; font-size: 0.8rem; margin-inline-end: 8px; }
        nav .lang-list a:not([aria-current])::before { content: ''; width: 0.8rem; margin-inline-end: 8px; }
'''

MOBILE_CSS = '''            .lang-toggle .lang-code { display: none; }
            .lang-toggle { padding: 6px; }
            .nav-home { display: none; }
'''

JS = '''
    // Globe language menu: open/close, close on outside click or Escape
    document.querySelectorAll('.lang-menu').forEach(menu => {
        const button = menu.querySelector('.lang-toggle');
        const list = menu.querySelector('.lang-list');
        const setOpen = open => { button.setAttribute('aria-expanded', open); list.hidden = !open; };
        button.addEventListener('click', e => { e.stopPropagation(); setOpen(list.hidden); if (!list.hidden) list.querySelector('a').focus(); });
        document.addEventListener('click', e => { if (!menu.contains(e.target)) setOpen(false); });
        document.addEventListener('keydown', e => { if (e.key === 'Escape' && !list.hidden) { setOpen(false); button.focus(); } });
    });
'''
