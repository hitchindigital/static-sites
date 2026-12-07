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
# Plausible analytics (Hitchin AI's own site key), with hash-based routing so #contact, #questions etc. count as pages
pa = soup.new_tag('script', src='https://plausible.io/js/pa-LhZBPTxzvXbc4Brzqf-SJ.js')
pa['async'] = ''
head.append(pa)
pa_init = soup.new_tag('script')
pa_init.string = ('window.plausible=window.plausible||function(){(plausible.q=plausible.q||[]).push(arguments)},'
                  'plausible.init=plausible.init||function(i){plausible.o=i||{}};'
                  'plausible.init({hashBasedRouting:true})')
head.append(pa_init)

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
    "Finding where AI will really save your team time",
    'Setting up Copilot, Gemini, ChatGPT or Claude securely',
    'Practical training using real tasks from your work',
    'A clear policy on what can and can\'t be shared',
    'Automating repetitive admin between your apps',
    f'Ongoing support from {link("https://hitchin.it", "Hitchin IT")}',
]))

# "Where AI helps most": a second list after the first, built from the same list element
set_html(q('#text16'), 'Where AI helps most')
helps = copy.copy(q('#list01'))
helps['id'] = 'list04'
helps['class'] = ['list-component', 'instance-1']
set_html(helps.select_one('ul'), li_list([
    'Drafting emails, quotes and posts for you to check',
    'Summarising long documents and email threads',
    'Finding answers in your own documents and price lists',
    'Tidying spreadsheets and pulling out key figures',
    'Turning meeting recordings into notes and actions',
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

# Move "Talk to us about AI" up, directly under the first list, so it's visible on first load
talk = copy.copy(q('#buttons01'))
talk['id'] = 'buttons05'
for li in talk.select('li')[1:]:
    li.decompose()
for t in talk.select('[id^="buttons01-"]'):
    t['id'] = t['id'].replace('buttons01-', 'buttons05-')
for svg in talk.select('svg[aria-labelledby^="buttons01-"]'):
    svg['aria-labelledby'] = svg['aria-labelledby'].replace('buttons01-', 'buttons05-')
q('#buttons01').select('li')[0].decompose()
q('#list01').insert_after(talk)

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
             'Registered in England No. 06065709. VAT No. 898 4752 49. '
             '<a href="https://hitchin.group/#privacy" target="_blank">Privacy policy</a></span>')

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
form['action'] = '/api/contact'
for fld in form.select('.field'):
    inp = fld.find(['input', 'textarea'])
    name = inp.get('name')
    if name == 'page-url':
        fld.decompose()
    elif name == 'phone':
        inp['placeholder'] = 'Phone (optional)'
        del inp['required']
    elif name == 'how-can-we-help':
        inp['name'] = inp['id'] = 'message'
        inp['id'] = 'form01-message'
        inp['placeholder'] = 'What would you like AI to help with?'
        inp['maxlength'] = '4000'
# Honeypot: hidden from people, filled in by bots
hp = frag('<div class="hg-hp" aria-hidden="true"><label for="form01-website">Leave this empty</label>'
          '<input id="form01-website" name="website" type="text" tabindex="-1" autocomplete="off"/></div>')
form.select_one('.actions').insert_before(hp)
form.select_one('.actions').insert_before(frag('<p class="hg-form-msg" role="alert" hidden></p>'))
form.select_one('.actions .label').string = 'Send'
form.find('input', attrs={'name': 'id'}).decompose()
head.append(frag('<style id="hg-form">.hg-hp{position:absolute!important;left:-9999px!important;width:1px;height:1px;overflow:hidden}'
                 '.hg-form-msg{margin:0 0 1rem;font-size:.9em;line-height:1.5;color:#A32D2D}'
                 '.form-component button[disabled]{opacity:.6;cursor:wait}</style>'))

or_text = copy.copy(q('#text04'))
or_text['id'] = 'text22'
set_html(or_text, f'Or email <a href="mailto:{EMAIL}">{EMAIL}</a>, or call <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.')
form.insert_after(or_text)

set_html(q('#text07'), "We'll be in touch shortly to arrange a chat about AI.")

out = str(soup)
# Carrd's script starts the (now removed) form; drop that one call
SUBMIT = """(function(){var f=document.getElementById('form01');if(!f)return;var msg=f.querySelector('.hg-form-msg'),btn=f.querySelector('button[type=submit]'),lbl=btn.querySelector('.label');
f.addEventListener('submit',function(e){e.preventDefault();msg.hidden=true;btn.disabled=true;lbl.textContent='Sending\u2026';
var d={};new FormData(f).forEach(function(v,k){d[k]=v;});
fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(function(r){return r.json().catch(function(){return {};}).then(function(j){if(!r.ok)throw new Error(j.error||'');return j;});})
.then(function(){f.reset();location.href='#done';})
.catch(function(err){msg.textContent=(err&&err.message)||'Sorry, your message could not be sent.';msg.textContent+=' You can also email hello@hitchin.group or call 01462 888 454.';msg.hidden=false;})
.then(function(){btn.disabled=false;lbl.textContent='Send';});});})();"""
# Carrd's own form handler posts to Carrd; replace it with ours (sends via this site's Worker)
out, n = re.subn(r"new form\('form01', \{[\s\S]*?optional: \[\],\}\);", SUBMIT, out)
assert n == 1, n
leftover = [s for s in ('Hitchin Cloud is part', 'cloud review', 'Book my free', 'data-domain="hitchin.cloud"') if s in out]
assert not leftover, leftover
open(OUT, 'w', encoding='utf-8').write(out)
print('wrote', OUT, len(out))
