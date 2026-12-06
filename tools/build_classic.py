"""The previous design, kept as a hidden backup in classic/.

tools/classic/index.html and tools/classic/he.html are frozen copies of the old
pages. Their content sections (tags, social icons, bio, book text, review quotes,
media, praise, publications) are refilled from tools/content.json on every build,
so the backup stays up to date. German and Arabic are then made from the English
page by tools/build_lang.py, as before. Run through tools/build_site.py.
"""
import os, re, subprocess, sys
from html import escape

NEW = ' target="_blank" rel="noopener"'
OLD_ICON = {
    'audio': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="2.5" width="6" height="11.5" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0"/><path d="M12 17.5v4M8.5 21.5h7"/></svg>',
    'video': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="5.5" width="13.5" height="13" rx="2"/><path d="M16 10.2l5.5-3.2v10l-5.5-3.2"/></svg>',
    'link': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6.5C10 5 7 4.5 3 4.5v14c4 0 7 .5 9 2 2-1.5 5-2 9-2v-14c-4 0-7 .5-9 2z"/><path d="M12 6.5v14"/></svg>',
}
EN_COMMENT = {'cat-books': 'BOOKS', 'cat-peer': 'PEER-REVIEWED', 'cat-other': 'OTHER ACADEMIC CONTRIBUTIONS',
              'cat-magazines': 'MAGAZINES & BLOGS', 'cat-reviews': 'REVIEWS'}


def t(s):
    """Plain text for HTML (keeps straight quotes as they are)."""
    return escape(s or '', quote=False)


def a(s):
    return escape(s or '', quote=True)


def fill(s, start, end, inner):
    """Replace what lies between the (unique) start marker and the next end marker."""
    assert s.count(start) == 1, ('marker not unique', start[:60], s.count(start))
    i = s.index(start) + len(start)
    j = s.index(end, i)
    return s[:i] + inner + s[j:]


def socials(C, ind):
    return ''.join('\n%s<a href="%s"%s aria-label="%s" title="%s"><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg></a>'
                   % (ind, a(x['href']), NEW, a(x['label']), a(x['label']),
                      ''.join('<path d="%s"/>' % a(d) for d in x.get('paths', [])))
                   for x in C['socials'])


def review_li(r):
    link = ' <a href="%s"%s>%s</a>' % (a(r['href']), NEW, t(r.get('read') or 'Read')) if r.get('href') else ''
    return '<li>%s%s</li>' % (r['html'], link)


def pub_item(it, ind, he=False):
    yr = it.get('year') or ''
    ycls = 'pub-year' if yr.isdigit() else 'pub-year text-label'
    ccls = 'pub-content ltr-content' if it.get('ltr') else 'pub-content'
    L = ['%s<div class="pub-item">' % ind,
         '%s    <div class="%s">%s</div>' % (ind, ycls, t(yr)),
         '%s    <div class="%s">' % (ind, ccls),
         '%s        <h4>%s</h4>' % (ind, it['title'])]
    if it.get('desc'):
        L.append('%s        <p>%s</p>' % (ind, it['desc']))
    aw = it.get('awards') or []
    if len(aw) == 1:
        L.append('%s        <span class="pub-award-tag">%s</span>' % (ind, t(aw[0])))
    elif aw:
        L.append('%s        <div %s>' % (ind, 'style="display: flex; flex-wrap: wrap; gap: 8px;"' if he else 'class="award-tags"'))
        L += ['%s            <span class="pub-award-tag">%s</span>' % (ind, t(x)) for x in aw]
        L.append('%s        </div>' % ind)
    rv = it.get('reviews')
    if rv and rv.get('items'):
        L.append('%s        <details class="pub-reviews">' % ind)
        L.append('%s            <summary>%s</summary>' % (ind, t(rv['summary'])))
        L.append('%s            <ul>' % ind)
        L += ['%s                %s' % (ind, review_li(r)) for r in rv['items']]
        L.append('%s            </ul>' % ind)
        L.append('%s        </details>' % ind)
    links = it.get('links') or []
    if links:
        out = []
        for l in links:
            if l.get('kind') == 'oa':
                out.append('<a href="%s"%s class="pub-link oa" title="Open Access">%s<span class="sr-only"> (Open Access)</span></a>'
                           % (a(l['href']), NEW, t(l['label'])))
            elif he:
                icon = '📥 ' if 'PDF' in l['label'] else '↗ '
                out.append('<a href="%s"%s class="pub-link">%s%s</a>' % (a(l['href']), NEW, icon, t(l['label'])))
            else:
                out.append('<a href="%s"%s class="pub-link %s">%s</a>' % (a(l['href']), NEW, l.get('kind') or 'web', t(l['label'])))
        L.append('%s        <div class="pub-links">' % ind)
        L += ['%s            %s' % (ind, x) for x in out]
        L.append('%s        </div>' % ind)
    L += ['%s    </div>' % ind, '%s</div>' % ind]
    return '\n'.join(L)


def english(C, s):
    s = fill(s, '<div class="interests-tag-cloud">', '\n            </div>',
             ''.join('\n                <span class="tag">%s</span>' % t(x) for x in C['tags']))
    s = fill(s, '<div class="sidebar-links social-icons">', '\n                </div>', socials(C, ' ' * 20))
    s = fill(s, '<div class="footer-socials social-icons">', '\n        </div>', socials(C, ' ' * 12))
    s = fill(s, '<h2>About Me</h2>', '\n        </div>', '\n' + '\n\n'.join('            <p>%s</p>' % p for p in C['aboutHtml']))
    s = fill(s, '<p class="book-desc">', '</p>', C['bookHtml'][0])
    s = fill(s, '<div class="quote-grid">', '\n        </div>', ''.join(
        '\n                <figure class="review-quote">'
        '\n                    <blockquote><p>%s</p></blockquote>'
        '\n                    <figcaption><strong>%s</strong>, <em>%s</em> <a href="%s"%s>%s</a></figcaption>'
        '\n                </figure>' % (t(q['text']), t(q['name']), t(q['venue']), a(q['href']), NEW, t(q['read']))
        for q in C['quotes']))
    s = fill(s, '<h3>Media &amp; Conversations</h3>', '\n        </div>\n\n        <div class="praise">', ''.join(
        '\n            <a href="%s"%s class="media-card">'
        '\n                <span class="media-icon">%s</span>'
        '\n                <div>'
        '\n                    <h4>%s</h4>'
        '\n                    <p>%s</p>'
        '\n                </div>'
        '\n            </a>' % (a(m['href']), NEW, OLD_ICON[m['kind']], t(m['title']), t(m['desc'])) for m in C['media']))
    s = fill(s, '<h3>Praise</h3>', '\n        </div>\n    </div>\n</section>', ''.join(
        '\n            <blockquote class="blurb">'
        '\n                <p>%s</p>'
        '\n                <cite>%s <span>— %s</span></cite>'
        '\n            </blockquote>' % (t(b['text']), t(b['name']), t(b['aff'])) for b in C['praise']))
    cats = []
    for c in C['pubs']['cats']:
        items = c['items']
        L = ['    <!-- %s -->' % EN_COMMENT.get(c['id'], c['id'].upper()),
             '    <div id="%s" class="category">' % c['id'],
             '        <h3 class="category-title">%s</h3>' % t(c['title'])]
        if c['id'] == 'cat-peer':
            L += ['', '        <div class="pub-group">'] + [pub_item(it, ' ' * 12) for it in items] + ['        </div>']
        else:
            L += [pub_item(it, ' ' * 8) for it in items]
        L.append('    </div>')
        cats.append('\n'.join(L))
    s = fill(s, '<p id="no-results" class="no-results" hidden>No publications match your search.</p>\n',
             '\n</section>\n\n</main>', '\n' + '\n\n'.join(cats))
    return s


def hebrew(C, s):
    s = fill(s, '<div class="interests-tag-cloud">', '\n            </div>',
             ''.join('\n                <span class="tag">%s</span>' % t(x) for x in C['tags']))
    s = fill(s, '<div class="social-icons" style="margin-top: 1.25rem;">', '\n            </div>', socials(C, ' ' * 16))
    s = fill(s, '<div class="footer-socials social-icons">', '\n    </div>', socials(C, ' ' * 8))
    s = fill(s, '<h2>אודות</h2>', '\n        </main>', ''.join('\n            <p>%s</p>' % p for p in C['aboutHtml']))
    s = fill(s, '<div class="book-description">', '\n            </div>', ''.join(
        '\n                <p%s>%s</p>' % ('' if i == 0 else ' style="margin-top:15px;"', p) for i, p in enumerate(C['bookHtml'])))
    s = fill(s, '<h3>ביקורות נבחרות</h3>', '\n        </div>\n\n        <div class="media-links">', ''.join(
        '\n            <div class="blurb">'
        '\n                <p>%s</p>'
        '\n                <cite>%s <span>%s</span></cite>'
        '\n            </div>' % (t(b['text']), t(b['name']), t(b['aff'])) for b in C['praise']))
    # media: the embedded SoundCloud player stays as it is; the cards after it come from the content file
    cards = [m for m in C['media'] if 'soundcloud.com' not in m['href']]
    start = s.index('class="media-card"')
    start = s.rindex('\n', 0, start)
    end = s.index('\n        </div>\n    </div>\n</section>', start)
    s = s[:start] + ''.join(
        '\n            <a href="%s"%s class="media-card"%s>'
        '\n                <span class="media-icon">%s</span>'
        '\n                <div>'
        '\n                    <h4>%s</h4>'
        '\n                    <p>%s</p>'
        '\n                </div>'
        '\n            </a>' % (a(m['href']), NEW, ' style="border: 1px solid var(--accent);"' if m['kind'] == 'link' else '',
                               OLD_ICON[m['kind']], t(m['title']), t(m['desc'])) for m in cards) + s[end:]
    cats = []
    for c in C['pubs']['cats']:
        L = ['    <div id="%s" class="category">' % c['id'],
             '        <h3 class="category-title">%s</h3>' % t(c['title'])]
        L += [pub_item(it, ' ' * 8, he=True) for it in c['items']]
        L.append('    </div>')
        cats.append('\n'.join(L))
    start = s.index('    <div id="cat-books" class="category">')
    end = s.index('\n</section>', start)
    s = s[:start] + '\n\n'.join(cats) + s[end:]
    return s


ASSETS = r'(portrait\.jpg|book-cover\.jpg|cover-he\.jpg|ex-libris\.js|ex-libris(?:-[a-z]+)?\.png)'


def finish(s):
    """Hidden backup: not indexed; shared images and scripts come from the site root."""
    year = str(__import__('datetime').date.today().year)
    s = re.sub(r'(&copy;|©)(\s*)\d{4}', lambda m: m.group(1) + m.group(2) + year, s)  # copyright: build year
    s = s.replace('<meta charset="UTF-8">', '<meta charset="UTF-8">\n    <meta name="robots" content="noindex, nofollow">', 1)
    s = re.sub(r'(src|href)="%s"' % ASSETS, r'\1="../\2"', s)
    s = re.sub(r'url\((["\']?)%s' % ASSETS, r'url(\1../\2', s)
    return s


def build(C, root):
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(root, 'classic')
    os.makedirs(out, exist_ok=True)
    tpl = lambda n: open(os.path.join(here, 'classic', n), encoding='utf-8').read()
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(english(C['en'], tpl('index.html')))
    open(os.path.join(out, 'he.html'), 'w', encoding='utf-8').write(hebrew(C['he'], tpl('he.html')))
    subprocess.run([sys.executable, os.path.join(here, 'build_lang.py'), out], check=True, stdout=subprocess.DEVNULL)
    for n in ('index.html', 'he.html', 'de.html', 'ar.html'):
        p = os.path.join(out, n)
        s = open(p, encoding='utf-8').read()
        open(p, 'w', encoding='utf-8').write(finish(s))
        print('wrote classic/' + n)
