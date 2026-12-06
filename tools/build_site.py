#!/usr/bin/env python3
"""Build the whole site from tools/content.json:

  - the current design ("Ex Libris") at the site root: index.html, he.html, de.html, ar.html
  - the previous design, kept as a hidden backup, in classic/ (see tools/build_classic.py)

    python3 tools/build_site.py          # from anywhere
"""
import hashlib, json, os, sys
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT
C = json.load(open(os.path.join(ROOT, 'tools', 'content.json'), encoding='utf-8'))
C.pop('_readme', None)
# the copyright line always shows the year the site was built
import datetime, re
YEAR = str(datetime.date.today().year)
for _k in ('en', 'he', 'de', 'ar'):
    C[_k]['copy'] = re.sub(r'(©\s*)\d{4}', r'\g<1>' + YEAR, C[_k]['copy'])
# lists that are identical on the English, German and Arabic pages are stored once, under "en"
for _k in ('de', 'ar'):
    C[_k]['quotes'] = [dict(q, read=C[_k]['readLabel']) for q in C['en']['quotes']]
    C[_k]['praise'] = C['en']['praise']
    C[_k]['allReviews'] = {'summary': C[_k]['allReviewsSummary'],
                           'items': [dict(r, read=C[_k]['readLabel']) for r in C['en']['allReviews']['items']]}

FILES = {'en': 'index.html', 'he': 'he.html', 'de': 'de.html', 'ar': 'ar.html'}
LANGS = [('en', 'EN', 'English', "'Jost', sans-serif"), ('he', 'עב', 'עברית', "'Heebo', sans-serif"),
         ('de', 'DE', 'Deutsch', "'Jost', sans-serif"), ('ar', 'عر', 'العربية', "'IBM Plex Sans Arabic', sans-serif")]
LATIN = {'display': "'Jost', Futura, 'Century Gothic', sans-serif", 'body': "'EB Garamond', Garamond, Georgia, serif",
         'track': '0.18em', 'case': 'uppercase', 'bscale': '1', 'ital': 'italic'}
FONTS = {'en': LATIN, 'de': LATIN,
         'he': {'display': "'Heebo', 'Assistant', Arial, sans-serif", 'body': "'Heebo', 'Assistant', Arial, sans-serif",
                'track': '0', 'case': 'none', 'bscale': '0.9', 'ital': 'normal'},
         'ar': {'display': "'IBM Plex Sans Arabic', Tahoma, sans-serif", 'body': "'IBM Plex Sans Arabic', Tahoma, sans-serif",
                'track': '0', 'case': 'none', 'bscale': '0.92', 'ital': 'normal'}}
TAGS = {'en': [[('it', 'Historian of'), ('sc', 'knowledge')], [('it', 'and'), ('sc', 'migration')]],
        'de': [[('it', 'Historiker des'), ('sc', 'Wissens')], [('it', 'und der'), ('sc', 'Migration')]]}
EN_SUB_TEXT = 'From German Scholarship to Middle Eastern Studies in Israel'
EN_SUB = [('it', 'From'), ('sc', 'German Scholarship'), ('it', 'to'), ('sc', 'Middle Eastern Studies'), ('it', 'in'), ('sc', 'Israel')]
FONT_LINK = ('https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500&family=EB+Garamond:ital,wght@0,400;0,500;1,400'
             '&family=Heebo:wght@300;400;500&family=IBM+Plex+Sans+Arabic:wght@300;400;500&display=swap')
HE_COVER = 'cover-he.jpg'  # 760x1163, from the publisher's high-resolution cover
EMAIL = 'amitlevy5@tauex.tau.ac.il'
LEAVES = [('45%', '9%'), ('47%', '31%'), ('58%', '33%')]
NEW = ' target="_blank" rel="noopener"'


def asset(name):
    """name?v=<content hash>, so browsers fetch a fresh copy whenever the file changes."""
    with open(os.path.join(OUT, name), 'rb') as fh:
        return '%s?v=%s' % (name, hashlib.md5(fh.read()).hexdigest()[:8])

ICON = {
    'audio': '<svg viewBox="0 0 24 24"><rect x="9" y="2.5" width="6" height="11.5" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0"/><path d="M12 17.5v4M8.5 21.5h7"/></svg>',
    'video': '<svg viewBox="0 0 24 24"><path d="M7 4.5v15l12-7.5z"/></svg>',
    'link': '<svg viewBox="0 0 24 24"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
}
MAIL_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true" style="fill:none;stroke:currentColor;stroke-width:1.6">'
            '<rect x="2.5" y="5" width="19" height="14" rx="1.5"/><path d="m3 6 9 7 9-7"/></svg>')
SEARCH_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>'
AWARD_SVG = ('<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true" style="fill:none;stroke:currentColor;stroke-width:1.8">'
             '<circle cx="12" cy="9" r="6"/><path d="m8.5 14-2 8 5.5-3 5.5 3-2-8"/></svg>')
LEAF_SVG = '<svg viewBox="0 0 24 24"><path d="M3 21c0-9 6-16 18-18-1 12-8 18-18 18z"/><path d="M3 21C8 15 12 11 17 7"/></svg>'

# UI strings the design leaves implicit
UI = {
    'en': {'skip': 'Skip to content', 'main_nav': 'Main', 'lang_nav': 'Language', 'email': 'Email', 'none': 'No publications match your search.'},
    'de': {'skip': 'Zum Inhalt springen', 'main_nav': 'Hauptmenü', 'lang_nav': 'Sprache', 'email': 'E-Mail'},
    'ar': {'skip': 'انتقل إلى المحتوى', 'main_nav': 'القائمة الرئيسية', 'lang_nav': 'اللغة', 'email': 'البريد الإلكتروني'},
    'he': {'skip': 'דילוג לתוכן', 'main_nav': 'ניווט ראשי', 'lang_nav': 'שפה', 'email': 'דוא״ל', 'none': 'לא נמצאו פרסומים התואמים לחיפוש.'},
}
OA = {}  # the live pages say "(Open Access)" in English on every language


def e(s):
    return escape(s or '', quote=True)


def parts(seq, sc_style=''):
    out = []
    for kind, txt in seq:
        if kind == 'it':
            out.append('<em>%s</em> ' % e(txt))
        else:
            out.append('<span class="sc"%s>%s</span> ' % (sc_style, e(txt)))
    return ''.join(out).rstrip()


def socials(t):
    out = []
    for s in t['socials']:
        inner = ''.join('<path d="%s"/>' % e(d) for d in s.get('paths', []))
        inner += ''.join('<circle cx="%s" cy="%s" r="%s"/>' % (c['cx'], c['cy'], c['r']) for c in s.get('circles') or [])
        out.append('<a class="soc" href="%s" aria-label="%s" title="%s"%s><svg viewBox="0 0 24 24" aria-hidden="true">%s</svg></a>'
                   % (e(s['href']), e(s['label']), e(s['label']), NEW, inner))
    return out


def review_li(r):
    link = ''
    if r.get('href'):
        link = '<a class="lnk ul" href="%s"%s>%s</a>' % (e(r['href']), NEW, e(r.get('read') or 'Read'))
    return '<li><span dir="auto">%s</span>%s</li>' % (r['html'], link)


def pub_li(it, code):
    meta = ''.join('<span class="aw">%s</span>' % e(a) for a in it.get('awards') or [])
    for l in it.get('links') or []:
        oa = l.get('kind') == 'oa'
        sr = '<span class="vh"> (%s)</span>' % OA.get(code, 'Open Access') if oa else ''
        meta += '<a class="lnk ul pl%s" href="%s"%s%s>%s%s</a>' % (
            ' oa' if oa else '', e(l['href']), NEW, ' title="Open Access"' if oa else '', e(l['label']), sr)
    rev = ''
    if it.get('reviews') and it['reviews'].get('items'):
        rev = ('<details class="revs sm"><summary>%s</summary><ul>%s</ul></details>'
               % (e(it['reviews']['summary']), ''.join(review_li(r) for r in it['reviews']['items'])))
    # items flagged ltr (English/German entries on the Hebrew page) read and align left-to-right
    return ('<li class="pub"><span class="yr">%s</span><div%s><h4 class="t" dir="auto" style="font-weight:400">%s</h4>'
            '%s%s%s</div></li>'
            % (e(it.get('year')), ' dir="ltr" class="ltr"' if it.get('ltr') else '', it['title'], '<p class="d" dir="auto">%s</p>' % it['desc'] if it.get('desc') else '',
               '<div class="meta">%s</div>' % meta if meta else '', rev))


def publications(t, code, arrow):
    p = t['pubs']
    h = ['<section id="publications" style="background:#FBF8F1;border-top:1px solid #E4D9C4"><div class="pubs">',
         '<h2 class="cap">%s</h2>' % e(p['heading'])]
    if p['mode'] == 'full':
        default = min(1, len(p['cats']) - 1)
        h.append('<div class="tabs" role="toolbar" aria-label="%s">' % e(p['heading']))
        for i, c in enumerate(p['cats']):
            label = (p.get('tabs') or [])[i] if i < len(p.get('tabs') or []) else c['title']
            on = i == default
            h.append('<button type="button" class="tab%s" aria-pressed="%s" data-cat="%s">%s<span class="n">%d</span></button>'
                     % (' on' if on else '', 'true' if on else 'false', e(c['id']), e(label), len(c['items'])))
        h.append('</div>')
        h.append('<label class="search">%s<input type="search" placeholder="%s" aria-label="%s"></label>'
                 % (SEARCH_SVG, e(p['search']), e(p['search'])))
        h.append('<div class="pcats" data-default="%s">' % e(p['cats'][default]['id']))
        for c in p['cats']:
            h.append('<div class="pcat" id="%s"><h3 class="pcat-h">%s</h3><ol class="plist">%s</ol></div>'
                     % (e(c['id']), e(c['title']), ''.join(pub_li(it, code) for it in c['items'])))
        h.append('</div>')
        h.append('<p class="nohits" role="status" hidden>%s</p>' % e(p.get('noResults') or UI[code].get('none', '')))
    else:
        h.append('<p style="margin:0 auto;max-width:640px;text-align:center;font-size:20px;line-height:1.65;color:#384545">%s</p>' % e(p['text']))
        if p.get('extraHeading') and p.get('items'):
            h.append('<div style="display:flex;flex-direction:column"><h3 class="eyebrow" style="margin:0 0 12px;font-weight:400">%s</h3><ol class="plist">' % e(p['extraHeading']))
            for m in p['items']:
                h.append('<li class="pub" style="grid-template-columns:minmax(0,1fr)"><div><h4 class="t" style="font-weight:400" lang="de">%s</h4><p class="d">%s</p></div></li>'
                         % (e(m['title']), e(m['desc'])))
            h.append('</ol></div>')
        h.append('<a class="btn ghost" href="index.html#publications" style="align-self:center">%s <span aria-hidden="true">%s</span></a>'
                 % (e(p['button']['label']), arrow))
    h.append('</div></section>')
    return '\n'.join(h)


def page(code):
    t = C[code]
    f = FONTS[code]
    ui = UI[code]
    rtl = t['dir'] == 'rtl'
    arrow = '←' if rtl else '→'
    style = '--display:%s;--body:%s;--track:%s;--case:%s;--bscale:%s;--ital:%s' % (
        f['display'], f['body'], f['track'], f['case'], f['bscale'], f['ital'])
    soc = socials(t)
    o = []
    w = o.append

    w('<!DOCTYPE html>\n<html lang="%s" dir="%s" class="no-js">\n<head>' % (t['htmlLang'], t['dir']))
    w('<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">')
    w("<script>document.documentElement.classList.replace('no-js','js')</script>")
    w(t['head'])
    w('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>')
    w('<link href="%s" rel="stylesheet">' % e(FONT_LINK))
    w('<link rel="stylesheet" href="%s">' % asset('style.css'))
    w('</head>')
    w('<body class="xp" dir="%s" style="%s">' % (t['dir'], e(style)))
    w('<a class="skip" href="#about">%s</a>' % e(ui['skip']))

    # header
    w('<header class="hdr-bar"><div class="wrap hdr">')
    w('<a href="#hero" class="cap navlnk" style="font-size:17px;font-weight:400;text-decoration:none">%s</a>' % e(t['name']))
    w('<nav aria-label="%s" class="cap" style="font-weight:400">' % e(ui['main_nav']))
    for href, label in zip(('#about', '#book-section', '#publications'), t['nav']):
        w('<a href="%s" class="lnk navlnk">%s</a>' % (href, e(label)))
    w('</nav>')
    w('<nav aria-label="%s" class="langs">' % e(ui['lang_nav']))
    for lc, short, label, font in LANGS:
        cur = ' aria-current="page"' if lc == code else ''
        w('<a href="%s" lang="%s" hreflang="%s"%s aria-label="%s" style="font-family:%s">%s</a>'
          % (FILES[lc], lc, lc, cur, e(label), e(font), short))
    w('</nav></div></header>')
    w('<main>')

    # hero
    w('<section id="hero" class="wrap hero"><div style="display:flex;flex-direction:column;gap:30px">')
    w('<h1 class="cap" style="color:#1F2A2A">%s</h1>' % ''.join('<span style="display:block">%s</span>' % e(x) for x in t['name'].split(' ')))
    if code in TAGS:
        w('<p class="tagline">%s</p>' % ''.join('<span style="display:block">%s</span>' % parts(line) for line in TAGS[code]))
    else:
        w('<p class="tagline">%s</p>' % e(t['sub']))
    w('<p style="margin:0;max-width:520px;font-size:19px;line-height:1.6;color:#3B4747">%s</p>' % e(t['role']))
    w('<div class="socs">%s<a class="soc" href="mailto:%s" aria-label="%s" title="%s">%s</a></div>'
      % (''.join(soc), EMAIL, e(ui['email']), e(ui['email']), MAIL_SVG))
    w('</div><div class="portrait">')
    w('<img src="portrait-960.jpg" srcset="portrait-640.jpg 640w, portrait-960.jpg 960w, portrait-1400.jpg 1400w" '
      'sizes="(max-width: 720px) 92vw, 560px" width="960" height="1200" alt="%s" fetchpriority="high">' % e(t['portraitAlt']))
    w('<div class="badge" aria-hidden="true"><div class="bmk"><span class="bmk-l bmk-base"></span><span class="bmk-l bmk-bird"></span></div></div>')
    w('</div></section>')
    w('<div class="band" aria-hidden="true"></div>')

    # about
    w('<section id="about" class="wrap about"><div style="display:flex;flex-direction:column;gap:22px">')
    w('<h2 class="cap">%s</h2>' % e(t['aboutHeading']))
    if t.get('specHeading'):
        w('<p class="eyebrow" style="margin:18px 0 0">%s</p>' % e(t['specHeading']))
    w('<div class="tags">%s</div></div>' % ''.join('<span class="tag">%s</span>' % e(x) for x in t['tags']))
    w('<div style="grid-column:span 2;max-width:720px">')
    for para in t['aboutHtml']:
        w('<p>%s</p>' % para)
    w('</div></section>')

    # book
    w('<section id="book-section" class="book"><div class="wrap book-grid">')
    if t.get('hebrewCover'):
        w('<img class="cover" src="%s" alt="%s" width="760" height="1163" style="aspect-ratio:760/1163" loading="lazy">' % (HE_COVER, e(t['coverAlt'])))
    else:
        w('<img class="cover" src="book-cover.jpg" alt="%s" width="380" height="570" loading="lazy">' % e(t['coverAlt']))
    w('<div style="display:flex;flex-direction:column;gap:26px">')
    w('<span class="award">%s%s</span>' % (AWARD_SVG, e(t['banner'])))
    w('<h2 class="cap">%s</h2>' % e(t['bookTitle']))
    if t['bookSub'] == EN_SUB_TEXT:
        w('<p lang="en" dir="ltr" style="margin:0;font-size:26px;line-height:1.45;color:#2D6863;text-align:start">%s</p>'
          % parts(EN_SUB, ' style="font-variant:small-caps;letter-spacing:0.06em"'))
    else:
        w('<p style="margin:0;font-size:26px;line-height:1.45;color:#2D6863">%s</p>' % e(t['bookSub']))
    if t.get('publisher'):
        w('<p class="eyebrow" style="margin:0;color:#4A5656">%s</p>' % e(t['publisher']))
    for bp in t['bookHtml']:
        w('<p style="margin:0;font-size:calc(20px * var(--bscale, 1));line-height:1.7;color:#384545;max-width:580px">%s</p>' % bp)
    if t.get('awardNote'):
        w('<p style="margin:0;font-size:18px;color:#A9440F">%s</p>' % e(t['awardNote']))
    w('<div style="display:flex;flex-wrap:wrap;gap:14px;align-items:center"><a class="btn" href="%s"%s>%s <span aria-hidden="true">%s</span></a></div>'
      % (e(t['order']['href']), NEW, e(t['order']['label']), arrow))
    w('</div></div></section>')

    # reception
    w('<section class="wrap recv" aria-label="%s">' % e(t['praiseHeading']))
    if t.get('quotes'):
        w('<div style="display:flex;flex-direction:column;gap:28px"><h2 class="cap" style="margin:0;font-size:40px;line-height:1.05">%s</h2><div class="qgrid">' % e(t['quotesHeading']))
        for q in t['quotes']:
            w('<figure class="qcard" lang="en" dir="ltr"><blockquote>%s</blockquote><figcaption><span><strong style="color:#1F2A2A;font-weight:500">%s</strong> · <em>%s</em></span>'
              '<a class="lnk ul" href="%s"%s lang="%s" style="font-family:%s;font-size:13px;letter-spacing:0.14em;text-transform:uppercase">%s</a></figcaption></figure>'
              % (e(q['text']), e(q['name']), e(q['venue']), e(q['href']), NEW, t['htmlLang'], e(f['display']), e(q['read'])))
        w('</div></div>')
    if t.get('allReviews'):
        he = code == 'he'
        w('<details class="revs" id="reviews"><summary>%s</summary><ul dir="%s" lang="%s">%s</ul></details>'
          % (e(t['allReviews']['summary']), 'rtl' if he else 'ltr', 'he' if he else 'en',
             ''.join(review_li(r) for r in t['allReviews']['items'])))
    w('<div class="two"><div><h3 class="eyebrow" style="margin:0 0 8px;font-weight:400">%s</h3>' % e(t['praiseHeading']))
    for b in t['praise']:
        w('<blockquote class="blurb" dir="auto"><p dir="auto">%s</p><cite dir="auto">%s · %s</cite></blockquote>' % (e(b['text']), e(b['name']), e(b['aff'])))
    w('</div><div style="display:flex;flex-direction:column;gap:14px"><h3 class="eyebrow" style="margin:0 0 8px;font-weight:400">%s</h3>' % e(t['mediaHeading']))
    for m in t['media']:
        w('<a class="media" href="%s"%s><span class="ic" aria-hidden="true">%s</span><span style="display:flex;flex-direction:column;gap:4px;min-width:0">'
          '<span style="font-size:21px;line-height:1.25" dir="auto">%s</span><span style="font-size:16px;line-height:1.45;color:#4A5656" dir="auto">%s</span></span></a>'
          % (e(m['href']), NEW, ICON[m['kind']], e(m['title']), e(m['desc'])))
    w('</div></div></section>')

    w(publications(t, code, arrow))
    w('</main>')

    # footer
    w('<footer id="contact" class="foot"><div class="wrap in">')
    w('<button type="button" class="ex-libris" aria-label="Ex libris"><span class="xl-art"><span class="xl-layer xl-full"></span>'
      '<span class="xl-layer xl-base"></span><span class="xl-layer xl-patch"></span><span class="xl-layer xl-bird"></span></span>'
      + '<span class="xl-seed"></span>' * 18
      + ''.join('<span class="xl-leaf" style="left:%s;top:%s">%s</span>' % (x, y, LEAF_SVG) for x, y in LEAVES)
      + '</button>')
    w('<h2 class="cap">%s</h2>' % e(t['footH2']))
    if t.get('footP'):
        w('<p style="margin:0;font-size:21px;font-style:var(--ital, italic);color:#CFC6B4">%s</p>' % e(t['footP']))
    w('<a class="mail" href="mailto:%s">%s</a>' % (EMAIL, EMAIL))
    w('<div class="socs dark" style="justify-content:center;padding-top:8px">%s</div>' % ''.join(soc))
    w('<p style="margin:40px 0 0;font-family:%s;font-size:13px;letter-spacing:0.1em;color:#A9B2B0">%s</p>' % (e(f['display']), e(t['copy'])))
    w('</div></footer>')
    w('<script src="%s" defer></script>' % asset('site.js'))
    w('</body>\n</html>\n')
    return '\n'.join(o)


if __name__ == '__main__':
    for code, fn in FILES.items():
        with open(os.path.join(OUT, fn), 'w', encoding='utf-8') as fh:
            fh.write(page(code))
        print('wrote ' + fn)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import build_classic
    build_classic.build(C, ROOT)
