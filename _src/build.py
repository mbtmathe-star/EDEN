"""Builds the Eden static site from one shared layout.

Run from the repo root:  python _src/build.py
Writes the HTML pages in place (same URLs as the original welcometoeden.co.za site)
and web-sized photos into img/g/. Content lives in this file; styles in css/eden.css,
behaviour in js/eden.js.
"""
import os, re, html, hashlib
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

HOME = '/'
ACC = '/p11/accommodation/accommodation-in-kimberley/'
REST = '/restaurant/'
CONF = '/p13/conferences/conference-and-function-venues-in-kimberley/'
GAL = '/gallery/'
CON = '/p3/contact-us/contact-eden-lodge,-restaurant-and-conference-centre/'
TP = '/trampoline-park/'
KTP = 'https://www.kimberleytrampolinepark.co.za/'  # the park's own site, where jumps are booked
KTP_BOOK = KTP + 'book#book'
CAFE = '/eden-cafe/'
PRIV = '/p4/privacy-policy.html'
COOK = '/p4/cookie-policy.html'
BOOKP = '/p4/booking-policy.html'
SITE = 'https://welcometoeden.co.za'

TEL, TEL_H = '+27603339333', '+27 60 333 9333'
WA = 'https://api.whatsapp.com/send?phone=27603339333'
MAIL = 'contact@welcometoeden.co.za'
MAP = 'https://maps.app.goo.gl/M81UKrrQJyFEoRz4A'
ADDR = '112 Landbou Rd, South Ridge, Kimberley, 8301'
MAP_EMBED = ('https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d749.451900015318!2d24.74805929440422'
             '!3d-28.778385580580963!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x1e9b1a26696c7e1d'
             '%3A0x50a8fcd6786b1cc!2sEden%20Restaurant%20%26%20Lodge!5e0!3m2!1sen!2sza!4v1740660885265!5m2!1sen!2sza')


# ---------- images ----------
def G(n):
    return f'/uploads/EdenLodgeRestaurantGallery-{n:02d}.jpg'

def E(name):
    return f'/uploads/eden/{name}.jpg'

NEW = ['entrance', 'guest-coffee-bed', 'room-green-throw', 'guest-reading-bed', 'guest-bed-plant', 'room-tray',
       'bathroom-shelf', 'guest-magazine', 'room-bed-magazine', 'garden-path', 'room-tray-close', 'guest-reading-tray',
       'coffee-station', 'room-green-throw-2', 'playground', 'entrance-2', 'reception-sign', 'cafe-sign',
       'pool-garden', 'play-area', 'braai-patio']

def web(src, w=900):
    """Web-sized copy of an /uploads photo (keeps aspect). Returns its URL."""
    name, ext = os.path.splitext(os.path.basename(src))
    png = ext.lower() == '.png'
    out = f'img/g/{name}-{w}.webp'
    if not os.path.exists(out):
        os.makedirs('img/g', exist_ok=True)
        im = Image.open(src.lstrip('/'))
        im = im.convert('RGBA' if png else 'RGB')
        if png and im.getbbox():
            im = im.crop(im.getchannel('A').getbbox())
        if im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        im.save(out, quality=78, method=6)
    return '/' + out

def size(src):
    im = Image.open(src.lstrip('/'))
    return im.width, im.height

def img(src, alt, cls='', w=None, lazy=True):
    s = web(src, w) if w else src
    iw, ih = size(s)
    return (f'<img src="{s}" alt="{html.escape(alt)}" width="{iw}" height="{ih}"'
            f'{" class=%s" % chr(34) + cls + chr(34) if cls else ""}{" loading=lazy decoding=async" if lazy else ""}>')


# ---------- shared layout ----------
NAV_STAY = [(ACC, 'Accommodation'), (REST, 'Restaurant'), (CAFE, 'Eden Caf&eacute;'), (CONF, 'Conferences &amp; Events'), (TP, 'Trampoline Park')]
NAV_EDEN = [(HOME, 'Home'), (GAL, 'Photo Gallery'), (CON, 'Contact Us')]

def ver(path):
    return hashlib.md5(open(path.lstrip('/'), 'rb').read()).hexdigest()[:8]

ARROW = '<span class="arr" aria-hidden="true"></span>'

def head(title, desc, path, hero_img=None):
    pre = f'<link rel="preload" as="image" href="{web(hero_img, 1600)}">' if hero_img else ''
    return f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}{hero_img or G(7)}">
<meta name="theme-color" content="#336633">
<link rel="icon" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/favicon.png">
<script src="/js/boot.js?v={ver('/js/boot.js')}"></script>
<link rel="stylesheet" href="/css/fonts.css?v={ver('/css/fonts.css')}">
<link rel="stylesheet" href="/css/eden.css?v={ver('/css/eden.css')}">
{pre}
<script async src="https://www.googletagmanager.com/gtag/js?id=G-WWD577N0KL"></script>
</head>'''

def header(path, plain=False):
    cur = lambda u: ' aria-current="page"' if u == path else ''
    stay = ''.join(f'<a href="{u}"{cur(u)}>{t}</a>' for u, t in NAV_STAY)
    eden = ''.join(f'<a href="{u}"{cur(u)}>{t}</a>' for u, t in NAV_EDEN)
    return f'''<body>
<a class="skip" href="#main">Skip to content</a>
<header class="hdr{' plain' if plain else ''}">
<div class="hdr-in">
<button class="menu-btn" type="button" data-open="menu" aria-controls="menu"><span class="burger" aria-hidden="true"></span><span class="t">Menu</span></button>
<a class="logo" href="/" aria-label="Eden home"><img class="lt" src="/img/logo-light.png" alt="Eden — a delightful dwelling" width="360" height="119"><img class="dk" src="/img/logo-dark.png" alt="" width="360" height="119"></a>
<div class="hdr-r"><a class="hdr-tel" href="tel:{TEL}">{TEL_H}</a><a class="btn" href="{CON}#enquire" data-open="book">Book now</a></div>
</div>
</header>
<div class="menu" id="menu" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Site menu">
<div class="menu-top"><img src="/img/logo-green.png" alt="Eden" width="360" height="119"><button class="menu-close" type="button" data-close>Close <i aria-hidden="true"></i></button></div>
<nav class="menu-body" aria-label="Main">
<div class="menu-col"><h4>Stay, dine &amp; play</h4>{stay}</div>
<div class="menu-col"><h4>Eden</h4>{eden}</div>
</nav>
<div class="menu-foot"><a href="tel:{TEL}">{TEL_H}</a><a href="{WA}">WhatsApp</a><a href="mailto:{MAIL}">{MAIL}</a><a href="{MAP}" target="_blank" rel="noopener">{ADDR}</a></div>
</div>
<div class="book" id="book" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Booking enquiry">
<div class="book-bg" data-close></div>
<div class="book-panel">
<button class="menu-close" type="button" data-close>Close <i aria-hidden="true"></i></button>
<h2>Plan your visit</h2>
<p class="note">Tell us what you have in mind and we will confirm availability with you directly.</p>
<form id="bookForm" action="{CON}">
<label class="field"><span>I would like to book</span><select name="kind"><option>Accommodation</option><option>Restaurant table</option><option>Eden Café</option><option>Conference or event</option><option>Trampoline Park</option></select></label>
<div class="dates row2"><label class="field"><span class="lbl-in">Check-in</span><input type="date" name="arrive"></label><label class="field"><span class="lbl-out">Check-out</span><input type="date" name="depart"></label></div>
<label class="field dates"><span>Guests</span><select name="guests"><option>1</option><option selected>2</option><option>3</option><option>4</option><option>5 – 10</option><option>10 – 50</option><option>50+</option></select></label>
<p class="note-box bk-note"><strong>Please note:</strong> children aged 0 – 18 are charged 100% of the sharing rate. A 50% deposit secures your booking; see our <a href="{BOOKP}">booking policy</a>.</p>
<button class="btn solid" type="submit">Continue {ARROW}</button>
</form>
</div>
</div>
<main id="main">'''

def footer():
    stay = ''.join(f'<li><a href="{u}">{t}</a></li>' for u, t in NAV_STAY)
    eden = ''.join(f'<li><a href="{u}">{t}</a></li>' for u, t in NAV_EDEN)
    return f'''</main>
<footer class="ftr">
<div class="wrap">
<div class="ftr-top">
<div><img src="/img/logo-light.png" alt="Eden — a delightful dwelling" width="360" height="119" loading="lazy"><p>Lodge, restaurant, conference centre and trampoline park in Kimberley.</p></div>
<div><h4>Discover</h4><ul>{stay}</ul></div>
<div><h4>Eden</h4><ul>{eden}</ul></div>
<div><h4>Visit</h4><ul><li><a href="tel:{TEL}">{TEL_H}</a></li><li><a href="{WA}">WhatsApp {TEL_H}</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li><li><a href="{MAP}" target="_blank" rel="noopener">{ADDR}, South Africa</a></li></ul></div>
</div>
<div class="ftr-bot"><span>&copy; <span id="yr">2026</span> Eden Est. All rights reserved.</span><nav aria-label="Legal"><a href="{BOOKP}">Booking Policy</a><a href="{PRIV}">Privacy Policy</a><a href="{COOK}">Cookie Policy</a></nav></div>
</div>
</footer>
<script src="/js/lenis.min.js?v={ver('/js/lenis.min.js')}" defer></script>
<script src="/js/eden.js?v={ver('/js/eden.js')}" defer></script>
</body>
</html>
'''

def page(path, title, desc, content, hero_img=None, plain=False):
    out = path.lstrip('/')
    if out == '' or out.endswith('/'):
        out += 'index.html'
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    content = re.sub(r'<span class="eyebrow[^"]*">.*?</span>', '', content)
    doc = head(title, desc, path, hero_img) + '\n' + header(path, plain) + '\n' + content + '\n' + footer()
    open(out, 'w', encoding='utf8', newline='\n').write(doc)
    print('wrote', out)


# ---------- building blocks ----------
def hero(src, eyebrow, h1, sub='', full=False, cue=True, cls=''):
    lines = ''.join(f'<span class="ln"><span>{l}</span></span>' for l in re.split(r'\s+(?=<em>)', h1))
    return f'''<section class="hero{'' if full else ' sub'}{(' ' + cls) if cls else ''}">
{img(src, '', 'hero-img', w=1600, lazy=False) if isinstance(src, str) else '<div class="slides">' + ''.join(img(x, '', 'hero-img' + (' on' if k == 0 else ''), w=1600, lazy=False) for k, x in enumerate(src)) + '</div>'}
<div class="hero-c">
<h1>{lines}</h1>
{f'<p class="hero-sub">{sub}</p>' if sub else ''}
</div>
</section>'''

def split(pic, eyebrow, title, body, cta=None, rev=False, tag='', wide=False, extra=''):
    btn = f'<a class="btn" href="{cta[0]}">{cta[1]} {ARROW}</a>' if cta else ''
    sub = f'<p class="sub">{eyebrow}</p>' if eyebrow else ''
    return f'''<div class="split{' rev' if rev else ''}">
<div class="split-img"><div class="reveal">{pic}</div></div>
<div class="split-txt rv d1"><h2>{title}</h2>{sub}{body}{extra}{btn}</div>
</div>'''

def feature(title, sub, text, pics, cta=None, rev=False, pq=''):
    if pq:
        link = f'<p class="pq-link"><a href="{cta[0]}">{cta[1]}</a></p>' if cta else ''
        tag = 'h3' if pq == 'season' else 'h2'
        return f'''<div class="pq-feat {pq}">
<div class="pq-pic"><div class="reveal settle">{pics}</div></div>
<div class="pq-txt rv d1"><{tag}>{title}</{tag}><p class="pq-sub">{sub}</p><p>{text}</p>{link}</div>
</div>'''
    btn = f'<a class="btn" href="{cta[0]}">{cta[1]} {ARROW}</a>' if cta else ''
    return f'''<div class="feature{' rev' if rev else ''}">
<div class="feature-pic"><div class="reveal">{pics}</div></div>
<div class="feature-txt rv d1"><h2>{title}</h2><p class="sub">{sub}</p><p class="prose">{text}</p>{btn}</div>
</div>'''

def marquee(srcs, alt='Eden'):
    srcs = [G(n) if isinstance(n, int) else n for n in srcs]
    row = ''.join(img(p, alt, w=900) for p in srcs)
    return f'<div class="marquee" aria-label="Photos of Eden"><div class="marquee-track"><div class="set">{row}</div><div class="set" aria-hidden="true">{row}</div></div></div>'

def band(src, script, h2, sub=''):
    return f'''<section class="band">
{img(src, '', w=1600)}
<div class="band-c rv"><span class="script">{script}</span><h2>{h2}</h2>{f'<p style="margin-top:20px">{sub}</p>' if sub else ''}</div>
</section>'''

def cta(script, h2, text, href, label):
    return f'''<section class="sec cta"><div class="narrow rv">
<span class="script">{script}</span><h2>{h2}</h2><span class="rule c"></span><p>{text}</p>
<a class="btn light" href="{href}">{label} {ARROW}</a>
</div></section>'''

def ticks(items, cols=False):
    return f'<ul class="ticks{" cols" if cols else ""}">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'

HOLIDAY = ('20 December 2026 &ndash; early January 2027', [('Monday', 'Closed'), ('Tuesday &ndash; Friday', '10:00 &ndash; 21:00'), ('Saturday', '09:00 &ndash; 21:00'), ('Sunday', '10:30 &ndash; 17:00')])

def holiday():
    """Holiday hours notice; hides itself after data-until. Set HOLIDAY = None to remove it."""
    if not HOLIDAY:
        return ''
    rows = ''.join(f'<div><dt>{d}</dt><dd>{h}</dd></div>' for d, h in HOLIDAY[1])
    return f'''<section class="holiday" data-until="2027-01-31" aria-label="Holiday hours"><div class="wrap holiday-in">
<div><h2>Holiday hours</h2><p>{HOLIDAY[0]}<br><small>Exact end date to be confirmed.</small></p></div>
<dl>{rows}</dl></div></section>'''

def hours_dl():
    return ('<dl><dt>Wed &amp; Thu</dt><dd>4pm – 9pm</dd><dt>Fri &amp; Sat</dt><dd>12pm – 9pm</dd>'
            '<dt>Sun – Tue</dt><dd>Closed</dd></dl>')

def strip(ids, sid, group):
    srcs = [G(n) if isinstance(n, int) else n for n in ids]
    items = ''.join(f'<a href="{p}" data-lb="{group}">{img(p, "Eden Lodge, Restaurant and Conference Centre", w=900)}</a>' for p in srcs)
    return f'<div class="strip" id="{sid}">{items}</div>'


# ---------- pages ----------
FAC = ['Secure, free parking', 'Braai facilities and a BBQ / picnic area', 
       'A refreshing outdoor pool', 'Restaurant',
       'Wi-Fi throughout the property', 'Kimberley Trampoline Park on site']

def two_up(left, right, flip=False):
    """Reference two-up: narrow portrait photo (1/3) beside a wide photo (2/3), equal height."""
    def col(cls, title, sub, text, src, alt, href, label):
        return (f'<div class="{cls}"><a href="{href}" class="pq-pic"><span class="reveal settle">{img(src, alt, w=1280)}</span></a>'
                f'<div class="pq-txt rv"><h3><a href="{href}">{title}</a></h3><p class="pq-sub">{sub}</p><p>{text}</p>'
                f'<p class="pq-link"><a href="{href}">{label}</a></p></div></div>')
    return f'<div class="pq-two{" flip" if flip else ""}">' + (col('r', *left) + col('l', *right) if flip else col('l', *left) + col('r', *right)) + '</div>'

def home():
    c = f'''{hero(G(7), '', 'A delightful <em>dwelling</em>', 'Lodge, restaurant, conference centre and trampoline park in Kimberley, where comfort and luxury meet exceptional service.', full=True, cls='pq-hero')}
<div class="pq-sheet">
<section class="sec pq-s01" id="start"><div class="pq-wrap rv">
<span class="script">Welcome to Eden</span>
<p class="lead">Our lodge offers a relaxing stay with stylish accommodation for those seeking a peaceful retreat. Whether you are travelling for business or leisure, Eden is the perfect place to unwind, connect and enjoy.</p>
<p class="quote">&ldquo;Eden promises a memorable experience for all who visit.&rdquo;</p>
</div></section>
<section class="sec pq-feats" style="padding-top:0"><div class="pq-wrap">
{feature('Accommodation', 'The Lodge &middot; from R790 per room',
  'Superior rooms for two and family rooms for up to four, each with a king-size bed, TV box, air conditioning, uncapped Wi-Fi and daily housekeeping. A peaceful home-away-from-home for travellers, families and business guests alike.',
  img(E('guest-reading-bed'), 'A guest relaxing in bed at Eden Lodge', w=1280),
  (ACC, 'Book Accommodation'), pq='season')}
{two_up(
  ('Conferences &amp; Events', 'Venues in Kimberley',
   'Live music, large events and celebrations in Purpose of Pleasure, and focused meetings and workshops in the VIP Hall, with audio-visual, catering and a dedicated team to look after every detail.',
   E('hall-10'), 'A dressed event table at Eden', CONF, 'Enquire on Availability'),
  ('Eden Caf&eacute;', 'My cup runneth over',
   'Great coffee, warm hospitality and memorable experiences come together. Your favourite coffee spot by day, your special event space by night.',
   E('cafe-tables'), 'Tables by the fireplace at Eden Cafe', CAFE, 'Discover Eden Caf&eacute;'))}
<div class="pq-feat season tp-row">
<div class="pq-pic"><div class="reveal settle">{img(E('tp-jump'), 'Kimberley Trampoline Park', w=1080)}</div></div>
<div class="pq-txt rv d1"><h3><a href="{TP}">Kimberley Trampoline Park</a></h3><p class="pq-sub">On the Eden grounds</p><p>Bounce, play and celebrate. Jump sessions, birthday parties and group visits for the whole family, just a few steps from the lodge and the restaurant.</p><p class="pq-link"><a href="{TP}">Now Open</a></p>
<div class="mini"><div class="mini-top"><a href="{REST}">{img(G(30), 'Loaded burger at the restaurant', w=640)}</a><div><h3><a href="{REST}">Restaurant</a></h3><p class="pq-sub">On the Eden grounds</p></div></div>
<p>A menu of hearty grills, ribs and generous sharing platters. Relaxed and family-friendly, with daily specials well worth asking about.</p><p class="pq-link"><a href="{REST}">Coming Soon</a></p></div></div>
</div>
</div></section>
{band(E('garden-dining-2'), 'Take refuge', 'In our greenery, <em>away from the crowds</em>', 'A sparkling pool, a braai area and quiet gardens to come back to at the end of the day.')}
<section class="sec find"><div class="wrap find-in">
<div class="find-txt rv"><h2>Finding Eden</h2><p class="sub">112 Landbou Road, South Ridge, Kimberley</p>
<p class="prose">Just 5km from Kimberley Airport and 3km from the Diamond Pavilion Mall, Eden is easy to reach and easy to settle into.</p>
<dl class="lines"><dt>Phone</dt><dd><a href="tel:{TEL}">{TEL_H}</a></dd><dt>WhatsApp</dt><dd><a href="{WA}">{TEL_H}</a></dd><dt>Email</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd><dt>Office</dt><dd>Mon – Fri, 9am – 4pm</dd><dt>Restaurant</dt><dd>Wed &amp; Thu 4pm – 9pm &middot; Fri &amp; Sat 12pm – 9pm</dd></dl>
<a class="btn" href="{MAP}" target="_blank" rel="noopener">Get Directions {ARROW}</a></div>
<div class="find-map rv d1"><iframe title="Map to Eden Lodge, 112 Landbou Road, Kimberley" src="{MAP_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
</div></section>
{holiday()}
{cta('Your stay awaits', 'Contact Eden today', 'Send us your dates and we will confirm availability, rates and anything else you need.', CON + '#enquire', 'Make an enquiry')}
</div>'''
    page(HOME, 'Eden Lodge, Restaurant &amp; Conference Centre in Kimberley',
         'Eden is a lodge, restaurant, conference centre and trampoline park in Kimberley offering comfortable accommodation to travellers, families, business people and contractors.',
         c, G(7))

def accommodation():
    sup = ['Choice of a luxurious king-size bed, or two &frac34; beds on request', 'Private bathroom', 'Uncapped Wi-Fi',
           'TV with TV box', 'Air conditioning and ceiling fan', 'Comfortable sitting area and desk',
           'Bar fridge, coffee and tea facilities', 'Daily cleaning service']
    fam = ['A sleeping area with a king-size bed', 'A second area with two &frac34; beds and a corner lounge unit',
           'En-suite bathroom', 'Uncapped Wi-Fi', 'TV with TV box', 'Air conditioning and ceiling fan',
           'Non-smoking, with a sitting area and desk', 'Bar fridge, coffee and tea facilities', 'Daily cleaning service']
    note = f'<p class="note-box"><strong>Please note:</strong> children aged 0 – 18 are charged 100% of the sharing rate. Check-in from 14:00, check-out by 10:00. Read our <a href="{BOOKP}">booking, payment &amp; house rules policy</a>.</p>'
    price = lambda r: f'<p class="price"><small>Starting from</small>{r} per room</p>'
    c = f'''{hero(E('guest-reading-tray'), 'Accommodation in Kimberley', 'Your home <em>away from home</em>', 'An exceptional retreat for travellers, families and business professionals alike.')}
<section class="sec intro center" id="start"><div class="narrow rv">
<span class="script">Rest well</span>
<p class="lead">Our rooms are designed with your comfort in mind, with modern amenities for a truly relaxing, stress-free stay. Whether you are planning a short getaway or an extended stay, Eden Lodge is the perfect home-away-from-home.</p>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
{split(img(E('guest-coffee-bed'), 'A guest with coffee in a Superior room', w=1280), 'Up to 2 adults', 'Superior Rooms', '<p>Thoughtfully appointed to provide a peaceful escape. Each room includes:</p>' + ticks(sup) + price('R790') + note, (CON + '?kind=Accommodation#enquire', 'Book a Superior Room'))}
{split(img(E('room-bed-magazine'), 'Family room at Eden Lodge', w=1280), 'Up to 4 adults', 'Family Rooms', '<p>Versatile living spaces for families and larger groups. Each family room features:</p>' + ticks(fam) + price('R1300') + note, (CON + '?kind=Accommodation#enquire', 'Book a Family Room'), rev=True)}
</div></section>
{band(G(22), 'Unwind', 'A pool, a braai and <em>space to breathe</em>')}
<section class="sec"><div class="wrap">
<div class="split"><div class="split-txt rv"><h2>Everything you need</h2><p class="sub">General facilities</p><p>Guests at Eden Lodge enjoy access to a host of on-site facilities designed to make your stay easy:</p>{ticks(FAC)}<p>Every detail is crafted to provide a refined and welcoming atmosphere, whether you are travelling alone, with family or on business.</p></div>
<div class="split-img rv d1">{img(E('playground'), 'The play area at Eden', w=1280)}</div></div>
</div></section>
<section class="sec mint tight"><div class="wrap">
<div class="head-row sec-head rv" style="margin-bottom:34px"><div><span class="eyebrow">The rooms</span><h2 class="h3">A closer look</h2></div><div class="strip-nav" data-strip="roomStrip"><button type="button" data-dir="prev" aria-label="Previous photos">&#8592;</button><button type="button" data-dir="next" aria-label="Next photos">&#8594;</button></div></div>
</div>{strip([E('room-tray'), E('guest-bed-plant'), E('bathroom-shelf'), E('guest-magazine'), E('coffee-station'), E('room-green-throw'), E('room-tray-close'), E('guest-coffee-bed')], 'roomStrip', 'rooms')}</section>
{holiday()}
{cta('Book your stay', 'Reserve a room', 'Contact us to find out more about our accommodation or to make a booking.', CON + '?kind=Accommodation#enquire', 'Book Accommodation')}'''
    page(ACC, 'Accommodation in Kimberley | Eden Lodge',
         'Superior and family rooms at Eden Lodge in Kimberley from R790 per room: king-size beds, TV box, air conditioning, uncapped Wi-Fi, pool and secure parking.', c, E('guest-reading-tray'))

def restaurant():
    c = f'''{hero(G(3), '', 'Good food, <em>good company</em>', 'A family-friendly restaurant in the heart of Eden.')}
<section class="sec intro center" id="start"><div class="narrow rv">
<span class="script">Pull up a chair</span>
<p class="lead">Our restaurant is the perfect spot for a night out with friends or family. Catch up with friends or simply enjoy some good food.</p>
</div></section>
<section class="sec" style="padding-top:0" id="menu"><div class="wrap">
<div class="dine">
<div class="dine-pic"><div class="reveal">{img(G(21), 'Sharing platter at the restaurant', w=1280)}</div></div>
<div class="dine-txt rv"><h2>Hearty grills &amp; platters</h2><p class="sub">Our menu &middot; daily specials</p>
<p>Ribs, wings, burgers and generous sharing platters, made to be enjoyed together. Be sure to ask about the daily specials.</p>
<a class="btn" href="{CON}?kind=Restaurant%20table#enquire">Reserve a Table {ARROW}</a></div>
<div class="dine-pic"><div class="reveal">{img(E('lounge-night'), 'The bar and lounge at the restaurant', w=1280)}</div></div>
</div>
</div></section>
{band(E('patio-lights'), 'Outdoors', 'Dinner under <em>Kimberley skies</em>')}
<section class="sec"><div class="wrap"><div class="info">
<div class="rv"><h3>Restaurant hours</h3>{hours_dl()}</div>
<div class="rv d1"><h3>Reserve a table</h3><dl><dt>Phone</dt><dd><a href="tel:{TEL}">{TEL_H}</a></dd><dt>WhatsApp</dt><dd><a href="{WA}">{TEL_H}</a></dd><dt>Email</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></dl></div>
<div class="rv d2"><h3>112 Landbou Road</h3><p>South Ridge, Kimberley, 8301</p><a class="link" href="{MAP}" target="_blank" rel="noopener">Get directions</a></div>
</div></div></section>
{cta('See you soon', 'Book a table', 'Contact us for bookings or to find out more about our restaurant and menu.', CON + '?kind=Restaurant%20table#enquire', 'Book a Table')}'''
    page(REST, 'Restaurant | Kimberley',
         'Restaurant: a family-friendly restaurant in Kimberley with grills and daily specials.', c, G(3))

def conferences():
    def venue(n, title, sub, text, pics, rev=False, cls=''):
        ph = ''.join(img(p, f'{title}', w=1280 if i == 0 else 640) for i, p in enumerate(pics))
        if not pics:
            return f'''<div class="venue noimg"><div class="rv"><h3>{title}</h3><p class="eyebrow" style="margin-bottom:16px">{sub}</p><p>{text}</p></div></div>'''
        return f'''<div class="venue{' rev' if rev else ''}{(' ' + cls) if cls else ''}">
<div class="venue-img{' one' if len(pics) == 1 else ''} rv">{ph}</div>
<div class="rv d1"><h3>{title}</h3><p class="eyebrow" style="margin-bottom:16px">{sub}</p><p>{text}</p></div>
</div>'''
    c = f'''{hero(E('hall-07'), 'Conference &amp; function venues', 'Where every event <em>becomes memorable</em>', 'Versatile spaces, modern amenities and attentive service in Kimberley.')}
<section class="sec intro center" id="start"><div class="narrow rv">
<span class="script">Gather at Eden</span>
<p class="lead">Perfectly situated for local and international guests, just 5km from Kimberley Airport and 3km from the Diamond Pavilion Mall. Whether you are planning a corporate conference, a wedding reception or a live music event, Eden has the space for it.</p>
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
<div class="sec-head center rv"><span class="eyebrow">Our signature venues</span><h2 class="h2">Our conference halls</h2></div>
{venue(1, 'Purpose of Pleasure', 'Live music &middot; large events', 'Ideal for live music performances and large-scale events, Purpose of Pleasure offers a spacious, adaptable layout that encourages interaction and enjoyment. Equipped with audio-visual technology and complemented by comprehensive catering, it transforms effortlessly for corporate functions, private parties or entertainment events.', [E('hall-04'), E('hall-08'), E('hall-12')])}
{venue(3, 'VIP Hall', 'Meetings &middot; workshops', 'Designed with productivity in mind, the VIP Hall is the space for business meetings, presentations and workshops. Its modern design and technology ensure a distraction-free environment, with our technical team on hand for anything you need.', [G(28)], rev=True, cls='office')}
</div></section>
{band(E('hall-14'), 'Style &amp; service', 'The perfect blend of <em>style and function</em>')}
<section class="sec"><div class="wrap">
<div class="acc-wrap"><div class="acc-head rv"><h2 class="h3">Everything for a seamless event</h2><p>Every venue comes with the support and extras you need, so you can focus on your guests.</p></div><div class="acc rv d1"><details class="acc-item" open><summary><span class="num">01</span><span class="t">Audio-visual</span><i aria-hidden="true"></i></summary><div class="acc-body"><p>Modern sound, projection and video systems in every venue.</p></div></details><details class="acc-item"><summary><span class="num">02</span><span class="t">Catering</span><i aria-hidden="true"></i></summary><div class="acc-body"><p>Tailored menus from our own kitchen, from coffee breaks to banquets.</p></div></details><details class="acc-item"><summary><span class="num">03</span><span class="t">Support</span><i aria-hidden="true"></i></summary><div class="acc-body"><p>A dedicated team on hand to help set up and run your day.</p></div></details><details class="acc-item"><summary><span class="num">04</span><span class="t">Accommodation</span><i aria-hidden="true"></i></summary><div class="acc-body"><p>Rooms on site for delegates, speakers and wedding guests.</p></div></details><details class="acc-item"><summary><span class="num">05</span><span class="t">Parking</span><i aria-hidden="true"></i></summary><div class="acc-body"><p>Secure, free parking for all your guests.</p></div></details><details class="acc-item"><summary><span class="num">06</span><span class="t">Location</span><i aria-hidden="true"></i></summary><div class="acc-body"><p>5km from Kimberley Airport and 3km from the Diamond Pavilion Mall.</p></div></details></div></div></div></div></section>
{holiday()}
{cta('Plan your event', 'Enquire on availability', 'Contact us to find out more about our venues or to make a booking.', CON + '?kind=Conference%20or%20event#enquire', 'Enquire on Availability')}'''
    page(CONF, 'Conference &amp; Function Venues in Kimberley | Eden',
         'Conference and function venues in Kimberley for conferences, weddings, live music and meetings, with audio-visual, catering and accommodation on site.', c, E('hall-07'))

GALLERY = [
    ('lodge', 'The Lodge', 'Rest &amp; unwind', [E(n) for n in ('chalets', 'guest-reading-bed', 'room-green-throw', 'guest-bed-plant', 'room-tray', 'guest-coffee-bed', 'bathroom-shelf', 'guest-reading-tray', 'room-green-throw-2', 'guest-magazine', 'coffee-station', 'room-bed-magazine', 'room-tray-close', 'chalets-2', 'chalets-pool', 'chalets-row')]),
    ('cafe', 'Eden Caf&eacute;', 'My cup runneth over', [E(n) for n in ('cafe-day', 'cafe-tables', 'cafe-bar', 'cafe-room', 'cafe-sign')]),
    ('dining', 'Dining', 'Restaurant', [E(n) for n in ('patio-lights',)] + [G(n) for n in (30, 21, 15)] + [E(n) for n in ('garden-dining-2', 'patio-lights-2')] + [G(n) for n in (1, 9, 10, 26)] + [E(n) for n in ('garden-dining', 'garden-night', 'garden-dining-3')] + [G(n) for n in (3, 29)]),
    ('events', 'Events', 'Conferences &amp; celebrations', [E(n) for n in ('hall-07', 'wed-02', 'hall-04', 'wed-03', 'hall-10', 'hall-05', 'wed-01', 'hall-08', 'hall-11', 'hall-12', 'hall-06', 'hall-09', 'hall-13', 'hall-14')] + [G(28)]),
    ('outdoors', 'Outdoors &amp; Play', 'Pool, gardens &amp; play area', [E(n) for n in ('entrance-night-2', 'play-trampoline-night')] + [G(n) for n in (7, 22, 16)] + [E(n) for n in ('playground', 'play-night', 'entrance-night')] + [G(n) for n in (35, 12, 41)]),
]

def gallery():
    nav = ''.join(f'<a href="#{k}">{t}</a>' for k, t, _, _ in GALLERY)
    groups = ''
    for k, t, sub, srcs in GALLERY:
        tiles = ''.join(f'<a href="{p}" data-lb="{k}" class="rv">{img(p, t.replace("&amp;", "and").replace("&eacute;", "e") + " at Eden", w=900)}</a>' for p in srcs)
        groups += f'''<div class="gal-group" id="{k}"><div class="head-row rv"><div><span class="eyebrow">{sub}</span><h2 class="h3">{t}</h2></div><span class="count">{len(srcs)} photos</span></div>
<div class="masonry">{tiles}</div></div>'''
    c = f'''{hero(E('guest-bed-plant'), 'Photo gallery', 'Moments <em>at Eden</em>', 'The lodge, the restaurant, the venues and the gardens.')}
<nav class="gal-nav" id="start" aria-label="Gallery sections">{nav}</nav>
<section class="sec"><div class="wrap">{groups}</div></section>
{cta('Come and see', 'Experience Eden in person', 'We would love to welcome you. Get in touch to plan your stay, meal or event.', CON + '#enquire', 'Make an enquiry')}'''
    page(GAL, 'Photo Gallery | Eden Lodge, Restaurant &amp; Conference Centre',
         'Photo gallery of Eden in Kimberley: the lodge and rooms, Eden Café, the restaurant, conferences and events, the pool, gardens and play area.', c, E('guest-bed-plant'))

def contact():
    c = f'''{hero(E('entrance-night-2'), 'Contact us', 'We look forward <em>to welcoming you</em>', 'Eden Lodge, Restaurant and Conference Centre, Kimberley.', cue=False)}
<section class="sec" id="start"><div class="wrap"><div class="info">
<div class="rv"><span class="eyebrow">Contact details</span><h3>Talk to us</h3><dl><dt>Telephone</dt><dd><a href="tel:{TEL}">{TEL_H}</a></dd><dt>WhatsApp</dt><dd><a href="{WA}">{TEL_H}</a></dd><dt>Email</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></dl></div>
<div class="rv d1"><span class="eyebrow">Hours</span><h3>When to find us</h3><dl><dt>Office</dt><dd>Mon – Fri, 9am – 4pm</dd></dl><p style="margin:14px 0 6px;color:var(--ink)">Restaurant</p>{hours_dl()}</div>
<div class="rv d2"><span class="eyebrow">Physical address</span><h3>112 Landbou Road</h3><p>South Ridge, Kimberley, 8301<br>South Africa</p><a class="link" href="{MAP}" target="_blank" rel="noopener">Get directions</a></div>
</div></div></section>
{holiday()}
<section class="sec mint" id="enquire"><div class="wrap">
<div class="split"><div class="split-txt rv"><span class="script">Let us contact you</span><h2>Send an enquiry</h2><span class="rule"></span><p>Share a few details and our team will get back to you to confirm availability and rates.</p><p>Prefer to chat? <a class="link" href="{WA}">WhatsApp us</a></p></div>
<form id="enquiryForm" class="rv d1" method="post" action="https://formsubmit.co/contact@welcometoeden.co.za" novalidate>
<input type="hidden" name="_subject" value="Website enquiry - Eden Lodge, Restaurant and Conference Centre">
<input type="hidden" name="_template" value="table">
<input type="hidden" name="_captcha" value="false">
<label class="hp" aria-hidden="true">Leave empty<input type="text" name="_honey" tabindex="-1" autocomplete="off"></label>
<div class="row2"><label class="field"><span>Your name *</span><input name="Name" required maxlength="80" autocomplete="name"></label><label class="field"><span>Telephone *</span><input name="Telephone" type="tel" inputmode="tel" required maxlength="20" pattern="[0-9+\\(\\) \\-]{{7,20}}" title="Please enter a valid phone number" autocomplete="tel"></label></div>
<div class="row2"><label class="field"><span>Email *</span><input name="email" type="email" required maxlength="125" autocomplete="email"></label><label class="field"><span>City / Town *</span><input name="City/Town" required maxlength="125" autocomplete="address-level2"></label></div>
<div class="row2"><label class="field"><span>Enquiry about</span><select name="kind"><option>Accommodation</option><option>Restaurant table</option><option>Eden Café</option><option>Conference or event</option><option>Trampoline Park</option><option>Something else</option></select></label><label class="field"><span>Guests</span><select name="guests"><option></option><option>1</option><option>2</option><option>3</option><option>4</option><option>5 – 10</option><option>10 – 50</option><option>50+</option></select></label></div>
<div class="row2"><label class="field"><span>Arrival / date</span><input type="date" name="arrive"></label><label class="field"><span>Departure</span><input type="date" name="depart"></label></div>
<label class="field"><span>Your enquiry</span><textarea name="Enquiry" maxlength="2000"></textarea></label>
<button class="btn solid" type="submit">Submit enquiry {ARROW}</button>
<p class="form-msg" role="status" aria-live="polite"></p>
</form></div>
</div></section>
<iframe class="map" title="Map to Eden Lodge, 112 Landbou Road, Kimberley" src="{MAP_EMBED}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>'''
    page(CON, 'Contact Eden Lodge, Restaurant &amp; Conference Centre | Kimberley',
         'Contact Eden in Kimberley: +27 60 333 9333, WhatsApp or contact@welcometoeden.co.za. 112 Landbou Rd, South Ridge, Kimberley.', c, E('entrance-night-2'))

def legal(path, title, src, heading=None):
    body = open(src, encoding='utf8').read()
    body = re.sub(r'<h1>.*?</h1>', '', body, flags=re.S)
    body = re.sub(r'(<h3>)\s*(<br\s*/?>\s*)+', r'\1', body)
    body = re.sub(r'(\s*<br\s*/?>\s*(&nbsp;)?\s*)+</h3>', '</h3>', body)
    body = re.sub(r'<p>\s*<br\s*/?>\s*', '<p>', body)
    c = f'''<section class="sec" style="padding-top:clamp(140px,16vw,200px)"><div class="narrow legal">
<span class="eyebrow">Eden Est.</span><h1 class="h2">{heading or title}</h1><span class="rule"></span>
{body}
</div></section>'''
    page(path, f'{title} | Eden Guest House and Conference Centre', f'{title} of Eden Guest House and Conference Centre, Kimberley. Read how we look after your booking, your stay and your information.', c, plain=True)


def cafe():
    c = f'''{hero(E('cafe-day'), '', 'Eden <em>Caf&eacute;</em>', 'From coffee moments to special occasions')}
<section class="sec intro center" id="start"><div class="narrow rv">
<span class="script">My cup runneth over</span>
<p class="lead">Welcome to Eden Caf&eacute;, a charming and inviting space at Eden Est, where great coffee, warm hospitality and memorable experiences come together.</p>
</div></section>
<section class="sec pq-feats" style="padding-top:0"><div class="pq-wrap">
{feature('Coffee by day', 'Relax and unwind', 'During the day, Eden Caf&eacute; serves as a welcoming coffee spot where guests can relax, unwind and enjoy a delicious cup of coffee in a comfortable and peaceful atmosphere. Whether you are meeting a friend, enjoying a quiet moment, having a casual business meeting or simply treating yourself to a coffee break, Eden Caf&eacute; is the perfect place to pause and enjoy the moment.', img(E('cafe-bar'), 'Inside Eden Cafe', w=1280), (WA, 'WhatsApp us'), pq='season')}
{feature('Events by night', 'Private event venue', 'As the day transitions into evening, our caf&eacute; can be transformed into a beautiful and versatile private event venue, offering a unique setting for intimate gatherings and special occasions. From birthday celebrations, baby showers and bridal showers to business functions, private dinners and small celebrations, Eden Caf&eacute; provides a warm and welcoming space that can be tailored to suit your event.', img(E('cafe-room'), 'The main room at Eden Cafe', w=1280), (CON + '?kind=Conference%20or%20event#enquire', 'Enquire about an event'), pq='suites')}
</div></section>
<section class="sec intro center mint"><div class="narrow rv">
<p class="lead">With its cosy atmosphere and flexible layout, Eden Caf&eacute; offers the best of both worlds &ndash; a delightful daytime coffee experience and a charming venue for celebrating life&rsquo;s special moments.</p>
<p class="sig">Eden Caf&eacute; &ndash; Your favourite coffee spot by day, your special event space by night.</p>
</div></section>
{holiday()}
{cta('See you soon', 'Visit Eden Caf&eacute;', 'Call or message us to find out more about the caf&eacute;.', CON + '#enquire', 'Contact Eden')}'''
    page(CAFE, 'Eden Caf&eacute; | Kimberley', 'Eden Café at Eden Est, Kimberley: your favourite coffee spot by day, your special event space by night.', c, E('cafe-day'))

def fb_video(url, label):
    """Facebook video, centred under a heading; plays muted once when scrolled to. Contact buttons below."""
    return f'''<section class="sec fbv" aria-label="{label}"><div class="fbv-in">
<h2 class="script">Watch this space</h2>
<div class="fbv-frame"><div class="fb-video" data-href="{url}" data-width="auto" data-show-text="false" data-allowfullscreen="true" data-autoplay="false"></div></div>
<div class="fbv-ctl"><a class="btn solid" href="{url}" target="_blank" rel="noopener">Check Facebook for updates {ARROW}</a><a class="btn" href="tel:{TEL}">Call {TEL_H} {ARROW}</a><a class="btn" href="{WA}">WhatsApp us {ARROW}</a></div>
</div></section>'''

def trampoline():
    """Trampoline Park: open, with the park's details; jumps are booked on the park's own site."""
    c = f'''{hero([E('tp-jump'), E('tp-hoops')], '', 'Kimberley Trampoline Park <em>now open</em>', 'One-hour jumps for R100 per jumper, on the Eden grounds.', full=True, cue=False)}
<section class="sec intro center"><div class="narrow rv">
<span class="script">We&rsquo;re open</span>
<p class="lead">Trampolines wall to wall, a foam pit, a climbing wall, a sticky wall and slam-dunk courts. Fun for kids, teens and adults, on weekends and in the school holidays.</p>
<p style="margin-top:26px"><strong>Holiday opening hours</strong><br>Tue&ndash;Thu 10:00&ndash;18:00 &middot; Fri&ndash;Sat 09:00&ndash;21:00 &middot; Sun 11:00&ndash;18:00 &middot; Closed Mon</p>
<p style="margin-top:18px">Every jumper needs park grip socks (R40 a pair) and a signed waiver. Birthday parties and groups: WhatsApp us on {TEL_H}.</p>
<div class="fbv-ctl"><a class="btn solid" href="{KTP_BOOK}" target="_blank" rel="noopener">Book your jump {ARROW}</a><a class="btn" href="{KTP}" target="_blank" rel="noopener">Visit the Trampoline Park website {ARROW}</a><a class="btn" href="{WA}">WhatsApp us {ARROW}</a></div>
</div></section>
<section class="sec fbv" aria-label="Kimberley Trampoline Park video"><div class="fbv-in">
<div class="fbv-frame"><div class="fb-video" data-href="https://www.facebook.com/reel/1087522283687919" data-width="auto" data-show-text="false" data-allowfullscreen="true" data-autoplay="false"></div></div>
<div class="fbv-ctl"><a class="btn" href="https://www.facebook.com/reel/1087522283687919" target="_blank" rel="noopener">Check Facebook for updates {ARROW}</a></div>
</div></section>'''
    page(TP, 'Kimberley Trampoline Park | Now Open at Eden', 'Kimberley Trampoline Park at Eden is open: one-hour jumps for R100 per jumper, foam pit, climbing wall, sticky wall and slam-dunk courts. Book online.', c, E('tp-jump'))

def coming_soon(path, name, photo, line, title, desc, ref=None, video=''):
    text = '' if video else f'''<section class="sec intro center"><div class="narrow rv">
<span class="script">Watch this space</span>
<p class="lead">We are putting the finishing touches to {ref or name}. In the meantime, our team is happy to help with any questions.</p>
<p style="margin-top:34px"><a class="btn" href="tel:{TEL}">Call {TEL_H} {ARROW}</a> &nbsp; <a class="btn" href="{WA}">WhatsApp us {ARROW}</a></p>
<p style="margin-top:22px"><a class="link" href="/">Back to Eden</a></p>
</div></section>'''
    c = f'''{hero(photo, '', name + ' <em>coming soon</em>', line, full=True, cue=False)}
{video}
{text}{holiday() if path == REST else ''}'''
    page(path, title, desc, c, photo if isinstance(photo, str) else photo[0])

def not_found():
    c = f"""<section class="sec intro center" style="padding-top:clamp(150px,18vw,230px)"><div class="narrow">
<span class="script">Lost your way?</span><h1 class="h2">We could not find that page</h1>
<p style="margin-top:22px">It may have moved or no longer exist. Let us help you find your way back.</p>
<p style="margin-top:30px"><a class="btn solid" href="/">Back to home {ARROW}</a> &nbsp; <a class="btn" href="{CON}">Contact us {ARROW}</a></p>
<p style="margin-top:34px"><a class="link" href="{ACC}">Accommodation</a> &nbsp; <a class="link" href="{CONF}">Conferences</a> &nbsp; <a class="link" href="{CAFE}">Eden Caf&eacute;</a></p>
</div></section>"""
    page('/404.html', 'Page Not Found | Eden Lodge, Kimberley', 'This page could not be found on the Eden Lodge website.', c, plain=True)
    f = open('404.html', encoding='utf8').read()
    f = re.sub(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex">', f)
    open('404.html', 'w', encoding='utf8', newline='\n').write(f)

def sitemap():
    urls = [HOME, ACC, REST, CAFE, CONF, TP, GAL, CON, BOOKP, PRIV, COOK]
    open('sitemap.xml', 'w', encoding='utf8', newline='\n').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')

if __name__ == '__main__':
    pol = os.path.join(os.path.dirname(__file__), 'policies')
    home(); accommodation(); conferences(); gallery(); contact()
    coming_soon(REST, 'Restaurant', G(3), 'Our restaurant page is on its way.',
                'Restaurant | Eden | Coming Soon', 'The restaurant at Eden in Kimberley: hearty grills, ribs and sharing platters in a relaxed, family-friendly setting. Page coming soon; call or WhatsApp us.', ref='our restaurant')
    cafe()
    trampoline()
    legal(PRIV, 'Privacy Policy', os.path.join(pol, 'privacy.html'))
    legal(COOK, 'Cookie Policy', os.path.join(pol, 'cookie.html'))
    legal(BOOKP, 'Booking Policy', os.path.join(pol, 'booking.html'), 'Accommodation: Booking, Payment &amp; House Rules')
    not_found(); sitemap()
