"""Build hitchin.ai's index.html from the published hitchin.cloud page.

The Hitchin Group's Carrd sites share one template, so the AI site starts from
the Cloud page's own markup, styles and section script, then swaps in the AI
brand colour, logo and content. Run:  python3 build/build.py /path/to/cloud.html
"""
import re, sys, json, copy
from bs4 import BeautifulSoup, NavigableString

SRC = sys.argv[1]
OUT = 'public/index.html'

TEAL = '#5CC6B8'          # Hitchin AI brand colour
TINT = '#DEEDE6'          # 15% teal over the page background (#F5F4EE), for links at rest
EMAIL = 'hello@hitchin.group'
PHONE_DISPLAY, PHONE_TEL = '01462 888 454', '+441462888454'
MAPS = 'https://www.google.com/maps/search/?api=1&query=16b+Brand+Street+Hitchin+SG5+1JE'
TITLE = 'Hitchin AI | Practical AI for businesses in Hitchin'
DESC = ('Helping small and medium-sized businesses in Hitchin use AI safely: choosing the right tools, '
        'setting up Copilot, Gemini, ChatGPT or Claude properly, and training your team.')

html = open(SRC, encoding='utf-8').read()

# ---------- head: brand colour, custom CSS, metadata ----------
html = re.sub(r'#FFC755', TEAL, html, flags=re.I)
html = re.sub(r'%23FFC755', '%23' + TEAL[1:], html, flags=re.I)   # colours inside SVG data URIs (list bullets)
assert not re.search('FFC755', html, re.I)
html = html.replace('#F6EDD7', TINT)
# Cloud-only accessibility overrides (dark text on yellow) don't apply to teal
html = re.sub(r'<style id="hg-a11y">[\s\S]*?</style>', '', html)
# Hover text is white on every brand except Cloud
def white_hover(m):
    return m.group(0).replace('color:#4A4847!important', 'color:#FFFFFF!important')
html = re.sub(r'<style id="hg-(hover|tint)">[\s\S]*?</style>', white_hover, html)
# Not Carrd any more: drop Carrd's Cloudflare email obfuscation, and Cloud's analytics
html = re.sub(r'<script[^>]*email-decode[^>]*></script>', '', html)
html = re.sub(r'<script[^>]*plausible[^>]*></script>', '', html)

soup = BeautifulSoup(html, 'html.parser')
head = soup.head

def set_meta(attr, key, value):
    for m in head.find_all('meta', attrs={attr: key}):
        m['content'] = value

head.title.string = TITLE
set_meta('name', 'description', DESC)
set_meta('property', 'og:site_name', TITLE)
set_meta('property', 'og:title', TITLE)
set_meta('property', 'og:description', DESC)
set_meta('property', 'og:image', 'https://hitchin.ai/assets/images/share.jpg')
set_meta('property', 'og:url', 'https://hitchin.ai')
set_meta('name', 'theme-color', TEAL)
for l in head.find_all('link'):
    rel = ' '.join(l.get('rel') or [])
    if rel == 'canonical': l['href'] = 'https://hitchin.ai'
    if rel == 'icon': l['href'] = 'assets/images/favicon.png'
    if rel == 'apple-touch-icon': l['href'] = 'assets/images/apple-touch-icon.png'

schema = {
    '@context': 'https://schema.org',
    '@type': 'ProfessionalService',
    'name': 'Hitchin AI',
    'url': 'https://hitchin.ai',
    'description': DESC,
    'email': EMAIL,
    'telephone': PHONE_TEL,
    'image': 'https://hitchin.ai/assets/images/share.jpg',
    'logo': 'https://hitchin.ai/assets/images/logo.svg',
    'address': {'@type': 'PostalAddress', 'streetAddress': '16b Brand Street', 'addressLocality': 'Hitchin',
                'postalCode': 'SG5 1JE', 'addressCountry': 'GB'},
    'areaServed': ['Hitchin', 'Letchworth', 'Baldock', 'Hertfordshire'],
    'parentOrganization': {'@type': 'Organization', 'name': 'The Hitchin Group Ltd', 'url': 'https://hitchin.group'},
}
ld = soup.new_tag('script', type='application/ld+json')
ld.string = json.dumps(schema, separators=(',', ':'))
head.append(ld)

# ---------- helpers ----------
def frag(markup):
    return BeautifulSoup(markup, 'html.parser')

def set_html(el, markup):
    el.clear()
    for c in list(frag(markup).contents):
        el.append(c)

def li_list(items):
    return ''.join(f'<li><p>{i}</p></li>' for i in items)

def q(sel):
    el = soup.select_one(sel)
    assert el is not None, sel
    return el

def link(href, text):
    return f'<a href="{href}">{text}</a>'

# ---------- home ----------
logo = q('#image01 img')
logo['src'] = 'assets/images/logo.svg'
logo['alt'] = 'Hitchin AI'

set_html(q('#text02'), 'Making AI work for you.')
set_html(q('#text09'), "We help small and medium-sized businesses in and around Hitchin put AI to work safely. "
         "We'll help you choose the right tools, set them up properly and show your team how to get real value from them. "
         "No hype and no jargon.")
set_html(q('#text10'), 'What we can help with')
set_html(q('#list01 ul'), li_list([
    "Finding where AI will genuinely save your team time, and where it won't",
    'Setting up business accounts for Microsoft 365 Copilot, Google Gemini, ChatGPT or Claude, with the right security settings',
    'Practical training for your team, using real tasks from your own work',
    'A clear AI use policy, so everyone knows what can and can\'t be shared',
    'Automating repetitive admin, like logging enquiries, drafting replies and moving information between your apps',
    f'Ongoing support from {link("https://hitchin.it", "Hitchin IT")} as the tools change',
]))

# "Where AI helps most": a second list after the first, built from the same list element
set_html(q('#text16'), 'Where AI helps most')
helps = copy.copy(q('#list01'))
helps['id'] = 'list04'
helps['class'] = ['list-component', 'instance-1']
set_html(helps.select_one('ul'), li_list([
    'Drafting emails, quotes, proposals and social posts for you to check and finish',
    'Summarising long documents, email threads and meeting notes',
    'Finding answers in your own documents, policies and price lists',
    'Tidying up spreadsheets and pulling out the figures you need',
    'Turning meeting recordings into notes and action points',
]))
t11 = q('#text11')
t11.insert_before(helps)

limits_head = copy.copy(q('#text16'))
limits_head['id'] = 'text21'
set_html(limits_head, 'Honest about the limits')
t11.insert_before(limits_head)
set_html(t11, "AI can get things wrong and sound confident while it does. We'll show your team when to double-check "
         "its work, and help you keep sensitive customer and business information out of tools that shouldn't have it.")

btn_labels = [('#contact', 'Talk to us about AI'), ('#how-it-works', 'How it works'),
              ('#questions', 'Questions?'), ('#about', 'About us')]
for a, (href, label) in zip(q('#buttons01').select('li > a'), btn_labels):
    a['href'] = href
    a.select_one('.label').string = label

set_html(q('#text15'), f"Moving to Microsoft 365 or Google Workspace first? {link('https://hitchin.cloud', 'Hitchin Cloud')} can sort it.")

# ---------- footer (shown on every section) ----------
q('#image02 img')['src'] = 'assets/images/logo.svg'
q('#image02 img')['alt'] = 'Hitchin AI'
set_html(q('#list03 ul'), li_list([
    f'<a href="mailto:{EMAIL}">{EMAIL}</a>',
    f'<a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>',
    f'<a href="{MAPS}" target="_blank">16b Brand Street, Hitchin SG5 1JE</a>',
]))
for sel in ('#text08', '#text01'):
    set_html(q(sel), '<span class="p">Established in 2007. 5-star Google reviews. Carbon neutral.</span>'
             '<span class="p">Hitchin AI is part of <a href="https://hitchin.group" target="_blank">The Hitchin Group</a> Ltd. <br/>'
             'Registered in England No. 06065709. VAT No. 898 4752 49.</span>')

gal = q('#gallery02 ul')
for img in gal.select('img'):
    img['src'] = 'assets/images/gallery/' + img['src'].split('/')[-1].split('?')[0]
ai_li = copy.copy(gal.select('li')[1])           # copy the Cloud entry, then make it AI
ai_li.a['href'] = 'https://hitchin.ai'
ai_li.a['class'] = ['thumbnail', 'n07']
ai_li.img['src'] = 'assets/images/gallery/ai.png'
ai_li.img['alt'] = ai_li.img['title'] = 'Hitchin AI'
gal.append(ai_li)

# ---------- how it works ----------
set_html(q('#list02 ol'), li_list([
    '<strong>Chat.</strong> We learn how your business works and where the time goes.',
    '<strong>Plan.</strong> An honest recommendation on which tools to use and where to start.',
    '<strong>Set up.</strong> We set up accounts, security and sharing settings properly.',
    '<strong>Train.</strong> Short, hands-on sessions for your team, using your own work.',
    '<strong>Support.</strong> Help from people you can visit on Brand Street, as AI keeps changing.',
]))

# ---------- questions ----------
qa = [
    ('Is our data safe?',
     "With business accounts from the major AI providers, your data isn't used to train their models by default. "
     "Free and personal accounts often work differently, so we'll check your settings and agree what should never go into an AI tool."),
    ('Do we need to be technical?', "No. If you can write an email, you can use AI well. We'll show you how."),
    ('Which AI tool should we use?',
     'It depends on what you already use. Copilot works inside Microsoft 365 and Gemini inside Google Workspace, '
     "while ChatGPT and Claude are strong all-rounders. We'll recommend what suits you."),
    ('How much does it cost?',
     "AI tools are usually charged per user, per month, by the provider. We'll give you a clear quote for our setup "
     'and training before we start, so there are no surprises.'),
    ('Will AI replace our staff?',
     "That's not what we're here for. We use it to take repetitive work off your team, so they have more time for the work that needs a person."),
    ('Who helps us afterwards?', f"Our sister company, {link('https://hitchin.it', 'Hitchin IT')}, supports you remotely and on site."),
]
set_html(q('#text13'), ''.join(f'<span class="p"><strong>{k}</strong><br/> {v}</span>' for k, v in qa))

# ---------- about ----------
set_html(q('#text18'), f"We are Hitchin AI, part of {link('https://hitchin.group', 'The Hitchin Group')}. "
         "We've been helping small and medium-sized businesses in and around Hitchin since 2007.")
set_html(q('#text14'), f"We're on {link(MAPS, 'Brand Street in Hitchin town centre')}. "
         'Ideally placed to support businesses in Hitchin, Letchworth, Baldock and across Hertfordshire.')

# ---------- contact (replaces Cloud's form, which only works on Carrd) ----------
sub = q('#subscribe-section')
sub['id'] = 'contact-section'
title = sub.select_one('.container-component')
for t in title.find_all(string=re.compile(r"Let's talk about the cloud")):
    t.replace_with("Let's talk about AI.")
set_html(q('#text04'), "Tell us a little about your business and what you'd like AI to help with, and we'll arrange a time to chat.")
form = q('#form01')
btns = copy.copy(q('#buttons02'))
btns['id'] = 'buttons03'
btns['class'] = ['buttons-component', 'instance-1', 'style-1']
form.replace_with(btns)
li = btns.select_one('li')
li2 = copy.copy(li)
li.a['href'] = f'mailto:{EMAIL}?subject=Hitchin%20AI%20enquiry'
li.a.select_one('.label').string = 'Email ' + EMAIL
li2.a['href'] = f'tel:{PHONE_TEL}'
li2.a['class'] = ['n02']
li2.a.select_one('.label').string = 'Call ' + PHONE_DISPLAY
btns.select_one('ul') if btns.name != 'ul' else None
btns.append(li2)
# Email and phone icons for those two buttons (copied from the Hitchin IT page's icon set)
icons = json.load(open('build/icons.json'))
sprite = soup.find('svg')
for key, sym in icons.items():
    sprite.append(frag(sym))
for a, key, ttl in ((li.a, 'email', 'Email'), (li2.a, 'phone', 'Phone')):
    a.svg.title.string = ttl
    a.svg.use['xlink:href'] = '#' + re.search(r'id="([^"]+)"', icons[key]).group(1)

# The thank-you page belonged to the form
q('#done-section').decompose()

out = str(soup)
# Carrd's script starts the (now removed) form; drop that one call
out, n = re.subn(r"new form\('form01', \{[\s\S]*?optional: \[\],\}\);", '', out)
assert n == 1, n
leftover = [s for s in ('Hitchin Cloud is part', 'cloud review', 'Book my free', 'data-domain="hitchin.cloud"') if s in out]
assert not leftover, leftover
open(OUT, 'w', encoding='utf-8').write(out)
print('wrote', OUT, len(out))
