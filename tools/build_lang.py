"""Run from the repo root: python3 tools/build_lang.py .
Build de.html and ar.html from index.html: same design, translated text,
a short publications section that points to the full English list."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lang_menu as LM

SITE = sys.argv[1]
src = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()

def one(s, old, new):
    assert s.count(old) == 1, ('expected once', old[:70], s.count(old))
    return s.replace(old, new)

def rx(s, pattern, new, flags=re.S):
    out, n = re.subn(pattern, lambda m: new, s, flags=flags)
    assert n == 1, ('pattern', pattern[:70], n)
    return out

# The English edition's review list, reused as-is (citations stay in the original)
REVIEWS_UL = re.search(r'<summary>6 reviews</summary>\s*(<ul>.*?</ul>)', src, re.S).group(1)

ORDER = [('en', 'index.html', 'English'), ('he', 'he.html', 'עברית'),
         ('de', 'de.html', 'Deutsch'), ('ar', 'ar.html', 'العربية')]

ALTERNATES = '\n'.join(
    f'    <link rel="alternate" hreflang="{c}" href="https://amitlevy.me/{"" if f == "index.html" else f}">'
    for c, f, n in ORDER)

T = {
 'de': dict(
    dir='ltr',
    title='Dr. Amit Levy | Historiker des Wissens und der Migration',
    desc='Dr. Amit Levy ist Assistant Professor (Senior Lecturer) am Department of Middle Eastern and African History der Universität Tel Aviv und forscht zur Wissensgeschichte, zu Migration und zur Geschichte der Nahoststudien.',
    og_desc='Assistant Professor an der Universität Tel Aviv. Autor von „A New Orient“.',
    portrait_alt='Porträt von Dr. Amit Levy',
    nav=['Start', 'Über mich', 'A New Orient', 'Publikationen'],
    hero_sub='Historiker des Wissens und der Migration',
    specialization='Forschungsschwerpunkte',
    tags=['Wissensgeschichte', 'Geschichte des Nahen Ostens', 'Imperialgeschichte',
          'Modernes Europa', 'Jüdische Studien', 'Israel-Studien'],
    about='Über mich',
    p1='Ich bin Kultur- und Ideenhistoriker und befasse mich mit der modernen Geschichte des Nahen Ostens, Europas und der Juden, mit Imperialgeschichte sowie mit globaler Wissensgeschichte. Meine Forschung untersucht, wie Ideen, wissenschaftliche Praktiken und Institutionen über Grenzen hinweg wandern und in imperialen und kolonialen Kontexten Gestalt annehmen. Dabei eröffnet sie multiperspektivische Zugänge zum intellektuellen und institutionellen Wandel der Moderne. Ich bin Assistant Professor (Senior Lecturer) am Department of Middle Eastern and African History der Universität Tel Aviv.',
    p2='Mein erstes Buch, <strong><em>A New Orient: From German Scholarship to Middle Eastern Studies in Israel</em></strong> (Brandeis University Press, 2024), untersucht, wie deutsche akademische Traditionen in neue politische und kulturelle Zusammenhänge wanderten. Das aus meiner Dissertation hervorgegangene Buch wurde von der Association for Jewish Studies mit dem <strong>Jordan Schnitzer First Book Publication Award</strong> ausgezeichnet. Eine hebräische Ausgabe erschien 2024 bei Magnes Press und erhielt den <strong>Ish-Shalom-Preis</strong> von Yad Yitzhak Ben-Zvi.',
    award_banner='Ausgezeichnet mit dem Jordan Schnitzer First Book Publication Award',
    publisher='Erschienen bei Brandeis University Press (2024)',
    book_desc='Das Buch zeichnet nach, wie deutsch-jüdische emigrierte Gelehrte die Nahoststudien im Mandatsgebiet Palästina und in Israel prägten, und zeigt das spannungsreiche Aushandeln zwischen den Traditionen der deutschen Philologie und den neuen politischen Realitäten des Nahen Ostens.',
    order='Bei Brandeis UP bestellen',
    cover_alt='Umschlag von A New Orient: From German Scholarship to Middle Eastern Studies in Israel',
    reviews='Rezensionen',
    read='Lesen',
    praise='Stimmen zum Buch',
    from_reviews='Aus den Rezensionen',
    all_reviews='Alle Rezensionen',
    media='Medien &amp; Gespräche',
    media_cards=[('The Tel Aviv Review (TLV1)', '„How do you say Orientalism in Hebrew?“ – ein Interview über die intellektuellen Wurzeln der israelischen Nahoststudien (Englisch).'),
                 ('Gespräch mit Arie M. Dubnov', 'Tauber Institute Author Conversations: über die Wanderung von Wissen und das deutsch-jüdische Erbe (Englisch).')],
    pubs='Publikationen',
    pubs_text='Meine vollständige Publikationsliste – Bücher, Aufsätze, Buchkapitel und Rezensionen auf Englisch, Hebräisch und Deutsch – finden Sie auf der englischen Seite.',
    pubs_extra=('Auf Deutsch', [
        ('2024', 'Den Orient erforschen: Kontakte zwischen jüdischen und arabischen Gelehrten in der Mandatszeit',
         'Jüdische Geschichte & Kultur. Magazin des Dubnow-Instituts 8 (2024/2025): 28–29.'),
        ('2018', 'Der wissenschaftliche Nachlass von Josef Horovitz',
         'Deutsches Literaturarchiv Marbach, Archives of German-Jewish Scholarship (2018).'),
    ]),
    pubs_button='Zur vollständigen Publikationsliste',
    connect='Kontakt',
    connect_text='Anfragen zu Forschungskooperationen oder zu <i>A New Orient</i>.',
    copy='&copy; 2026 Amit Levy',
    nav_label='Hauptnavigation',
 ),
 'ar': dict(
    dir='rtl',
    title='د. عميت ليفي | مؤرخ المعرفة والهجرة',
    desc='د. عميت ليفي أستاذ مساعد (محاضر أول) في قسم تاريخ الشرق الأوسط وأفريقيا في جامعة تل أبيب، متخصص في تاريخ المعرفة والهجرة وتاريخ دراسات الشرق الأوسط.',
    og_desc='أستاذ مساعد في جامعة تل أبيب، ومؤلف كتاب A New Orient.',
    portrait_alt='صورة د. عميت ليفي',
    nav=['الرئيسية', 'نبذة', 'الكتاب', 'المنشورات'],
    hero_sub='مؤرخ المعرفة والهجرة',
    specialization='مجالات البحث',
    tags=['تاريخ المعرفة', 'تاريخ الشرق الأوسط', 'التاريخ الإمبراطوري',
          'أوروبا الحديثة', 'الدراسات اليهودية', 'دراسات إسرائيل'],
    about='نبذة عني',
    p1='أنا مؤرخ ثقافي وفكري متخصص في التاريخ الحديث للشرق الأوسط وأوروبا وفي التاريخ اليهودي، وفي التاريخ الإمبراطوري والتاريخ العالمي للمعرفة. تتناول أبحاثي كيف تنتقل الأفكار والممارسات العلمية والمؤسسات عبر الحدود، وكيف تتشكّل في سياقات إمبراطورية واستعمارية، مقدّمةً منظورات متعددة لفهم التحولات الفكرية والمؤسسية الحديثة. أعمل أستاذًا مساعدًا (محاضر أول) في قسم تاريخ الشرق الأوسط وأفريقيا في جامعة تل أبيب.',
    p2='يتناول كتابي الأول، <strong><em lang="en" dir="ltr">A New Orient: From German Scholarship to Middle Eastern Studies in Israel</em></strong> (<span lang="en" dir="ltr">Brandeis University Press</span>، 2024)، انتقال التقاليد الأكاديمية الألمانية إلى سياقات سياسية وثقافية جديدة. نشأ الكتاب عن أطروحة الدكتوراه التي أعددتها، وحاز <strong>جائزة جوردان شنيتزر للكتاب الأول</strong> من رابطة الدراسات اليهودية. وصدرت طبعة عبرية منه عن دار ماغنس عام 2024، ونالت <strong>جائزة إيش-شالوم</strong> من معهد ياد يتسحاق بن تسفي.',
    award_banner='حائز على جائزة جوردان شنيتزر للكتاب الأول',
    publisher='صدر عن <span lang="en" dir="ltr">Brandeis University Press</span> (2024)',
    book_desc='يتتبع هذا الكتاب أثر العلماء اليهود الألمان المهاجرين في تأسيس دراسات الشرق الأوسط في فلسطين الانتدابية وفي إسرائيل، ويكشف عن التفاوض المعقّد بين تقاليد الفيلولوجيا الألمانية والواقع السياسي الناشئ في الشرق الأوسط.',
    order='اطلب الكتاب من <span lang="en" dir="ltr">Brandeis University Press</span>',
    cover_alt='غلاف كتاب A New Orient: From German Scholarship to Middle Eastern Studies in Israel',
    reviews='مراجعات',
    read='قراءة',
    praise='آراء في الكتاب',
    from_reviews='من المراجعات',
    all_reviews='جميع المراجعات',
    media='حوارات ولقاءات',
    media_cards=[('<span lang="en" dir="ltr">The Tel Aviv Review (TLV1)</span>', 'مقابلة بعنوان «<span lang="en" dir="ltr">How do you say Orientalism in Hebrew?</span>» حول الجذور الفكرية لدراسات الشرق الأوسط في إسرائيل (بالإنجليزية).'),
                 ('حوار مع أرييه م. دوبنوف', 'ضمن سلسلة حوارات المؤلفين في معهد تاوبر: عن انتقال المعرفة والإرث اليهودي الألماني (بالإنجليزية).')],
    pubs='المنشورات',
    pubs_text='تجدون القائمة الكاملة لمنشوراتي — الكتب والمقالات وفصول الكتب والمراجعات، بالإنجليزية والعبرية والألمانية — في الصفحة الإنجليزية.',
    pubs_extra=None,
    pubs_button='إلى القائمة الكاملة للمنشورات',
    connect='للتواصل',
    connect_text='للاستفسارات حول التعاون البحثي أو حول كتاب <i lang="en">A New Orient</i>.',
    copy='&copy; 2026 عميت ليفي',
    nav_label='القائمة الرئيسية',
 ),
}

EXTRA_CSS = {
 'de': '',
 'ar': '''
        /* Arabic: right-to-left, Arabic fonts, no letter-spacing (it breaks joined letters) */
        html[lang="ar"] body { font-family: 'IBM Plex Sans Arabic', 'Inter', sans-serif; }
        html[lang="ar"] h1, html[lang="ar"] h2, html[lang="ar"] h3,
        html[lang="ar"] .content-body h2, html[lang="ar"] .book-info h2 { font-family: 'Noto Naskh Arabic', 'Playfair Display', serif; }
        html[lang="ar"] .hero h1 { line-height: 1.3; }
        html[lang="ar"] *:not([lang="en"]):not([lang="en"] *) { letter-spacing: 0 !important; }
        html[lang="ar"] .content-body p { text-align: right; }
        html[lang="ar"] .tag { margin: 0 0 5px 5px; }
        html[lang="ar"] [lang="en"] { font-family: 'Inter', sans-serif; }
        html[lang="ar"] .book-info h2[lang="en"], html[lang="ar"] .book-subtitle[lang="en"] { font-family: 'Playfair Display', serif; text-align: right; }
''',
}

COMMON_CSS = '''
        /* Short publications section and review list (German / Arabic pages) */
        .review-list { list-style: none; margin: 0; padding: 0; }
        .review-list li { background: var(--sand); padding: 1rem 1.25rem; margin-bottom: 0.75rem; border-radius: 4px; font-size: 0.95rem; color: var(--muted); line-height: 1.5; }
        .review-list li strong { color: var(--primary); font-weight: 600; }
        .review-list li a { color: var(--accent); font-weight: 600; text-decoration: none; margin-inline-start: 4px; }
        .review-list li a::after { content: ' ↗'; }
        .review-list li a:hover { text-decoration: underline; }
        .all-reviews { margin-top: 2.5rem; }
        .all-reviews summary { cursor: pointer; font-weight: 600; font-size: 0.85rem; letter-spacing: 1px; text-transform: uppercase; color: var(--accent); margin-bottom: 1rem; }
        .all-reviews summary:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
        .pubs-short { max-width: 760px; }
        .pubs-short h2 { font-family: 'Playfair Display', serif; font-size: 3rem; color: var(--primary); margin-bottom: 1.5rem; }
        .pubs-short > p { font-size: 1.15rem; line-height: 1.8; margin-bottom: 2rem; }
        .pubs-short h3 { font-size: 0.8rem; letter-spacing: 2px; text-transform: uppercase; color: var(--accent); margin: 0 0 1rem; }
        .pubs-short .pub-mini { margin-bottom: 1.25rem; padding-inline-start: 1rem; border-inline-start: 2px solid var(--sand); }
        .pubs-short .pub-mini strong { display: block; color: var(--primary); font-weight: 600; }
        .pubs-short .pub-mini span { color: var(--muted); font-size: 0.95rem; }
        .pubs-short .btn-outline { display: inline-block; margin-top: 1rem; padding: 0.9rem 2rem; border: 1px solid var(--primary); color: var(--primary); text-decoration: none; font-weight: 600; font-size: 0.85rem; letter-spacing: 1px; border-radius: 2px; transition: background 0.3s, color 0.3s; }
        .pubs-short .btn-outline:hover { background: var(--primary); color: white; }
'''

def build(code):
    t = T[code]
    s = src
    s = one(s, '<html lang="en" class="no-js">', f'<html lang="{code}" dir="{t["dir"]}" class="no-js">')
    s = s.replace('Dr. Amit Levy | Historian of Knowledge and Migration', t['title'])
    s = rx(s, r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{t["desc"]}">')
    s = s.replace("Assistant Professor at Tel Aviv University. Author of 'A New Orient'.", t['og_desc'])
    s = one(s, '<link rel="canonical" href="https://amitlevy.me/">', f'<link rel="canonical" href="https://amitlevy.me/{code}.html">')
    s = one(s, '<meta property="og:url" content="https://amitlevy.me/">', f'<meta property="og:url" content="https://amitlevy.me/{code}.html">')
    s = rx(s, r'(    <link rel="alternate"[^\n]*\n)+', ALTERNATES + '\n')
    s = s.replace('content="Portrait of Dr. Amit Levy"', f'content="{t["portrait_alt"]}"')
    if code == 'ar':
        s = one(s, 'family=Inter:wght@300;400;500;600;700',
                'family=Inter:wght@300;400;500;600;700&family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&family=Noto+Naskh+Arabic:wght@500;700')
    # styles
    s = one(s, '    </style>\n</head>', COMMON_CSS + EXTRA_CSS[code] + '    </style>\n</head>')
    # menu
    s = one(s, '<nav id="nav" aria-label="Main">', f'<nav id="nav" aria-label="{t["nav_label"]}">')
    for en, tr in zip(['Home', 'About', 'A New Orient', 'Publications'], t['nav']):
        s, n = re.subn(r'(<a href="#[a-z-]+"(?: class="[^"]*")?>)' + re.escape(en) + '</a>', lambda m: m.group(1) + tr + '</a>', s, count=1)
        assert n == 1, ('menu item', en)
    s = rx(s, r'        <div class="lang-menu">\n.*?        </div>\n', LM.menu_html(code))
    # opening screen and about
    s = one(s, '<p>Historian of Knowledge and Migration</p>', f'<p>{t["hero_sub"]}</p>')
    if code == 'ar':
        s = one(s, '<h1>Dr. Amit Levy</h1>', '<h1>د. عميت ليفي</h1>')
    s = one(s, 'alt="Portrait of Dr. Amit Levy"', f'alt="{t["portrait_alt"]}"')
    s = one(s, '<h3 class="sidebar-heading">Research Specialization</h3>', f'<h3 class="sidebar-heading">{t["specialization"]}</h3>')
    for en, tr in zip(['History of Knowledge', 'Middle Eastern History', 'Imperial Studies', 'Modern Europe', 'Jewish Studies', 'Israel Studies'], t['tags']):
        s = one(s, f'<span class="tag">{en}</span>', f'<span class="tag">{tr}</span>')
    s = one(s, '<h2>About Me</h2>', f'<h2>{t["about"]}</h2>')
    s = rx(s, r'<p>I am a cultural and intellectual historian.*?</p>', f'<p>{t["p1"]}</p>')
    s = rx(s, r'<p>My first book, .*?</p>', f'<p>{t["p2"]}</p>')
    # book
    s = one(s, '<span class="award-banner">Jordan Schnitzer First Book Publication Award Winner</span>', f'<span class="award-banner">{t["award_banner"]}</span>')
    if code == 'ar':
        s = one(s, '<h2>A New Orient</h2>', '<h2 lang="en" dir="ltr">A New Orient</h2>')
        s = one(s, '<p class="book-subtitle">', '<p class="book-subtitle" lang="en" dir="ltr">')
    s = one(s, '<p class="publisher-info">Published by Brandeis University Press (2024)</p>', f'<p class="publisher-info">{t["publisher"]}</p>')
    s = rx(s, r'<p class="book-desc">.*?</p>', f'<p class="book-desc">{t["book_desc"]}</p>')
    s = one(s, 'class="btn-gold">Order from Brandeis UP</a>', f'class="btn-gold">{t["order"]}</a>')
    s = one(s, 'alt="Cover of A New Orient: From German Scholarship to Middle Eastern Studies in Israel"', f'alt="{t["cover_alt"]}"')
    # reception: review excerpts stay in English (with the full list below them),
    # media cards and headings translated, praise quotes kept in English
    s = one(s, '<h3>From the Reviews</h3>', f'<h3>{t["from_reviews"]}</h3>')
    s = s.replace('rel="noopener">Read</a></figcaption>', f'rel="noopener" lang="{code}">{t["read"]}</a></figcaption>')
    s = s.replace('<figure class="review-quote">', '<figure class="review-quote" lang="en" dir="ltr">' if code == 'ar' else '<figure class="review-quote" lang="en">')
    ul = REVIEWS_UL.replace('<ul>', '<ul class="review-list" lang="en" dir="ltr">', 1)
    ul = ul.replace('rel="noopener">Read</a>', f'rel="noopener" lang="{code}">{t["read"]}</a>')
    s = one(s, '        </div>\n    </div>\n\n    <div class="reception-container">',
            f'        </div>\n        <details class="all-reviews">\n            <summary>{t["all_reviews"]} (6)</summary>\n            {ul}\n        </details>\n    </div>\n\n    <div class="reception-container">')
    s = one(s, '<h3>Media &amp; Conversations</h3>', f'<h3>{t["media"]}</h3>')
    for (en_h, en_p), (h, p) in zip([('The Tel Aviv Review (TLV1)', r'["“]How do you say Orientalism in Hebrew\?["”].*?</p>'),
                                     ('Conversation with Arie M. Dubnov', r'Tauber Institute Author Conversations:.*?</p>')], t['media_cards']):
        s = one(s, f'<h4>{en_h}</h4>', f'<h4>{h}</h4>')
        s = rx(s, en_p, p + '</p>')
    s = one(s, '<h3>Praise</h3>', f'<h3>{t["praise"]}</h3>')
    if code == 'ar':
        s = s.replace('<blockquote class="blurb">', '<blockquote class="blurb" lang="en" dir="ltr">')
    # publications: short section
    extra = ''
    if t['pubs_extra']:
        head, items = t['pubs_extra']
        extra = f'        <h3>{head}</h3>\n' + '\n'.join(
            f'        <div class="pub-mini"><strong>{title}</strong><span>{where}</span></div>'
            for yr, title, where in items) + '\n'
    pubs = (f'<section id="publications">\n    <div class="pubs-short">\n        <h2>{t["pubs"]}</h2>\n'
            f'        <p>{t["pubs_text"]}</p>\n{extra}'
            f'        <a href="index.html#publications" lang="{code}" class="btn-outline">{t["pubs_button"]}</a>\n'
            '    </div>\n</section>')
    s = rx(s, r'<section id="publications">.*?</section>', pubs)
    # footer
    s = one(s, "<h2>Let's Connect!</h2>", f'<h2>{t["connect"]}</h2>')
    s = one(s, '<p>Inquiries regarding research collaborations or <i>A New Orient</i>.</p>', f'<p>{t["connect_text"]}</p>')
    s = one(s, '<p class="footer-copy">&copy; 2026 Amit Levy</p>', f'<p class="footer-copy">{t["copy"]}</p>')
    # the search box only exists on the English page
    s = one(s, "    searchBar.addEventListener('input', () => {", "    if (searchBar) searchBar.addEventListener('input', () => {")
    open(os.path.join(SITE, f'{code}.html'), 'w', encoding='utf-8').write(s)
    print('wrote', code)

for c in ('de', 'ar'):
    build(c)
