"""Builds the static site in public/ from the approved design boards (design/*.dc.html)."""
import re, os, json, html, subprocess
import creator
SHARED = creator.load('shared')
def js(lit): return json.loads(subprocess.run(['node','-e','process.stdout.write(JSON.stringify('+lit+'))'],capture_output=True,text=True,check=True).stdout)
D = 'design/'
OUT = 'public/'
BLOBS = {
 '9ac5eac2575b5b8b5da7695a102bdfc7': '/brand/wordmark-jules-ink.svg',
 '5100466aeefb05f4be22686d394463de': '/brand/wordmark-jules-white.svg',
 'c9d116b67501d89245a542431b5cf364': '/brand/wordmark-first-ink.svg',
 '376d5109af96203d995769c6f4b0900c': '/brand/wordmark-first-white.svg',
}
LINKS = {'Main.dc.html': '/', 'Building.dc.html': '/building', 'WorkingTogether.dc.html': '/working-together', 'Manifesto.dc.html': '/manifesto'}

def read(name): return open(D + name, encoding='utf-8').read()
def sub1(s, a, b, n=1):
    """Replace text that must exist exactly n times, so a design change can't silently skip a fix."""
    assert s.count(a) == n, (a[:90], s.count(a)); return s.replace(a, b)
CONTACT = SHARED['contact']
def contact_btn(size=17, h=48, light=False):
    bg, fg = ('#fff', '#1d1d1f') if light else ('#0071e3', '#fff')
    return (f'<a class="btn" href="{html.escape(CONTACT["url"])}" rel="noopener" style="display: inline-flex; align-items: center; gap: 6px; min-height: {h}px; padding: 0 26px; '
            f'border-radius: 999px; background: {bg}; color: {fg}; font-size: {size}px; font-weight: 500">{html.escape(CONTACT["label"])} <span aria-hidden="true">↗</span></a>')
GRADIENT = 'background: linear-gradient(92deg, #f59f00 0%, #e8590c 45%, #d6336c 100%); -webkit-background-clip: text; background-clip: text; color: transparent'

# ---------- one-pager alignment (16 Dec 2026) ----------
# Brings the A4 services one-pager onto the site: concrete deliverables per stage, credibility line,
# portrait, "I build, not just advise." ventures row, direct email.
EMAIL = CONTACT.get('email', '')
CRED = ("I've founded and sold creative agencies, taken a company from first idea to IPO, "
        "and raised millions for technology ventures through to exit.")
CRED_SOFT = "Several started on my kitchen table, so I know where to put the energy to get results."
# One order everywhere (matches the one-pager): ventures first, practice, then the product still in development.
VENTURES = [
    ('sonaverse', 'Sonaverse', 'https://sonaverse.ai', 'sonaverse.ai', '/ventures/sonaverse.svg'),
    ('lovesunny', 'Love Sunny', 'https://lovesunny.me', 'lovesunny.me', '/ventures/love-sunny.png'),
    ('kybernaut', 'Kybernaut', 'https://kybernaut.app', 'kybernaut.app', '/ventures/kybernaut.svg'),
    ('mktgxploit', 'mktgXploit', 'https://marketingexploit.com', 'marketingexploit.com', '/ventures/mktgxploit.svg'),
    ('daringexploit', 'Daring Exploit', 'https://daringexploit.com', 'daringexploit.com', '/ventures/daring-exploit.svg'),
    ('hummo', 'Hummo', 'https://gethummo.com', 'gethummo.com', '/ventures/hummo.svg'),
]
ICON = {k: icon for k, _, _, _, icon in VENTURES}
def email_link(color='inherit'):
    return f'<a class="mail" href="mailto:{html.escape(EMAIL)}" style="color: {color}">{html.escape(EMAIL)}</a>' if EMAIL else ''
def ventures_row():
    items = ''.join(
        f'<li><a class="vt" href="{u}" rel="noopener"{creator_track(k)}>'
        f'<img src="{icon}" alt="" width="48" height="48">'
        f'<span class="vt-name">{n}</span><span class="vt-url">{d}</span></a></li>'
        for k, n, u, d, icon in VENTURES)
    return ('<section class="ventures" aria-labelledby="build-not-advise" style="max-width: 1120px; margin: 0 auto; padding: 140px 24px 0">'
            '<div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 16px 48px">'
            '<h2 id="build-not-advise" style="margin: 0; font-size: clamp(40px, 5.6vw, 72px); line-height: 1.02; letter-spacing: -0.045em; font-weight: 700">I build, <span style="color: #86868b">not just advise.</span></h2>'
            '<p style="margin: 0; max-width: 440px; font-size: 17px; line-height: 1.5; color: #424245">Ventures and products I\'ve founded and built. <a href="/building" style="font-weight: 500">See what I\'m building ›</a></p>'
            '</div>'
            f'<ul class="vt-grid">{items}</ul></section>')
def creator_track(k):
    return creator.track('Project Click', project=k, placement='ventures_row')
def body(src):
    m = re.search(r'</helmet>\s*(.*)</x-dc>', src, re.S); return m.group(1)
def styles(src):
    return re.search(r'<style>(.*?)</style>', src, re.S).group(1)
def fix(s):
    for k, v in BLOBS.items(): s = s.replace('/_blob/' + k, v)
    for k, v in LINKS.items(): s = s.replace(f'href="{k}"', f'href="{v}"')
    return s
def cut(s, start, end, count=1):
    """Remove from the first occurrence of start through the end of the following end marker."""
    for _ in range(count):
        i = s.index(start); j = s.index(end, i) + len(end); s = s[:i] + s[j:]
    return s


VT_CSS = """
.vt-grid{list-style:none;margin:56px 0 0;padding:28px 0 0;border-top:1px solid #d2d2d7;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:24px}
.vt{display:flex;flex-direction:column;align-items:flex-start;gap:4px;color:#1d1d1f;text-decoration:none !important}
.vt img{width:48px;height:48px;object-fit:contain;margin-bottom:14px;border-radius:12px;transition:transform .3s cubic-bezier(.2,.8,.2,1)}
.vt-name{font-size:17px;font-weight:600;letter-spacing:-0.01em;transition:color .2s ease}
.vt-url{font-size:14px;color:#6e6e73;overflow-wrap:anywhere}.vt-grid li{min-width:0}
.vt:hover img{transform:translateY(-3px)}.vt:hover .vt-name{color:#0066cc}
@media (max-width:900px){.vt-grid{grid-template-columns:repeat(3,minmax(0,1fr));row-gap:36px}}
@media (max-width:480px){.vt-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
"""
HOME_CSS = ""
WT_CSS = VT_CSS + """
.wt-hero{margin-top:64px;display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:48px 80px;align-items:end}
.wt-portrait{width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;object-position:60% 20%;border-radius:28px;background:#f5f5f7}
@media (max-width:860px){.wt-hero{grid-template-columns:1fr}.wt-portrait{max-width:280px;aspect-ratio:1;grid-row:1}}
.de-card{margin-top:64px;padding:48px;border-radius:32px;background:#fff;display:grid;grid-template-columns:64px minmax(0,1fr);gap:24px 32px;align-items:start}
.de-card img{width:64px;height:64px}
.de-card h3{margin:0;font-size:clamp(26px,2.8vw,36px);line-height:1.1;letter-spacing:-0.03em;font-weight:700}
.de-card p{margin:16px 0 0;max-width:640px;font-size:19px;line-height:1.5;color:#424245}
.de-actions{margin-top:32px;display:flex;flex-wrap:wrap;align-items:center;gap:16px 28px}
@media (max-width:600px){.de-card{grid-template-columns:1fr;padding:32px 24px}.de-card img{width:52px;height:52px}}
"""

# ---------- Nav ----------
NAV_ITEMS = [('building', 'Building', '/building'), ('working', 'Working together', '/working-together'), ('manifesto', 'Manifesto', '/manifesto')]
def nav(active):
    src = body(read('Nav.dc.html'))
    links = ''.join(
        f'<a class="nl" href="{h}"' + (' aria-current="page"' if i == active else '') +
        f' style="display: inline-flex; align-items: center; min-height: 44px; font-size: 14px; padding: 0; ' + ('color: #1d1d1f; font-weight: 600' if i == active else 'color: #6e6e73; font-weight: 450') + f'">{l}</a>'
        for i, l, h in NAV_ITEMS)
    src = re.sub(r'<sc-for.*?</sc-for>', links, src, flags=re.S)
    src = cut(src, '<a class="pill"', '</a>')  # sona: later
    return '<a class="skip" href="#main">Skip to content</a>' + fix(src)

# ---------- Footer ----------
def footer():
    s = body(read('Footer.dc.html'))
    s = re.sub(r'<div style="display: flex; flex-wrap: wrap; gap: 12px">.*?</div>', '<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 12px 24px">' + contact_btn(15, 44) + (f'<span style="font-size: 15px; color: #6e6e73">or email {email_link("#1d1d1f")}</span>' if EMAIL else '') + '</div>', s, count=1, flags=re.S)  # subscribe: later
    s = sub1(s, 'The future is ours to design. <span style="color: #86868b">Let\'s talk about yours.</span>', 'Have an idea worth exploring? <span style="color: #6e6e73">Let\'s talk about it.</span>')
    s = s.replace('<a href="Thinking.dc.html">Thinking</a>', '').replace('<a href="About.dc.html">About</a>', '')
    s = s.replace('href="https://marketingexploit.com"', 'href="https://marketingexploit.com"')
    s = s.replace('<a href="WorkingTogether.dc.html">Daring Exploit</a>', '<a href="https://daringexploit.com" rel="noopener">Daring Exploit</a>')
    s = re.sub(r'(<p[^>]*>Ventures</p>\s*).*?(\s*</div>)', lambda m: m.group(1) + ''.join(f'<a href="{u}" rel="noopener">{n}</a>' for _, n, u, _, _ in VENTURES) + m.group(2), s, count=1, flags=re.S)
    # drop "Conversation" and "Elsewhere" columns (sona, contact, subscribe, social links: later)
    s = re.sub(r'<div style="display: flex; flex-direction: column; gap: 6px">\s*<p[^>]*>Conversation</p>.*?</div>\s*', '', s, flags=re.S)
    # "Elsewhere": social profiles from creators/shared.json, so every page lists the same channels
    social = json.load(open('creators/shared.json', encoding='utf-8'))['social']
    links = ''.join(f'<a href="{html.escape(x["url"])}" rel="me noopener">{html.escape(x["label"])}</a>' for x in social if x.get('url'))
    s = re.sub(r'(<p[^>]*>Elsewhere</p>\s*).*?(\s*</div>)', lambda m: m.group(1) + links + m.group(2), s, count=1, flags=re.S)
    s = s.replace('<p style="margin: 0"><a href="#">Privacy</a> · Privacy-conscious analytics, no ad tracking.</p>', '<p style="margin: 0"><a href="/privacy">Privacy</a> · Analytics only with your consent. <a href="/privacy#cookies">Cookie settings</a></p>')
    return fix(s)

def page(slug, title, desc, css, content, script=''):
    if 'id="main"' not in content: content = re.sub(r'<main(?![^>]*\bid=)', '<main id="main"', content, count=1)
    canonical = SHARED['site'] + ('/' if slug == 'index' else '/' + slug)
    doc = f'''<!doctype html>
<html lang="en-GB" data-page="{slug}">
<head>
<meta charset="utf-8">
{creator.GTM_HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta name="theme-color" content="#fbfbfd">
<link rel="icon" href="/brand/wordmark-J-ink.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@100..900&amp;family=Geist+Mono:wght@400;500&amp;display=swap">
<style>
*,*::before,*::after{{box-sizing:border-box}}
html{{scroll-padding-top:88px}}
img{{max-width:100%}}
.js-nav a{{text-decoration:none;transition:color .2s ease}}
.js-nav a.nl:hover{{color:#1d1d1f !important}}
.js-foot a{{color:#424245;text-decoration:none}}
.js-foot a:hover{{color:#1d1d1f;text-decoration:underline}}
:focus-visible{{outline:3px solid #0071e3;outline-offset:3px}}
.skip{{position:absolute;left:16px;top:-60px;z-index:100;padding:12px 18px;border-radius:999px;background:#1d1d1f;color:#fff;font:500 15px Geist,system-ui,sans-serif;text-decoration:none}}
.skip:focus{{top:12px}}
.mail{{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}}
@media (max-width:600px){{main a:not(.btn):not(.stage):not(.card):not(.vt):not(.sl){{display:inline-block;padding-block:10px;margin-block:-10px}}main button{{min-height:44px}}.js-foot a{{display:inline-block;padding:12px 0;min-width:44px}}.js-foot div[style*="flex-direction: column"]{{gap:0 !important}}.js-nav nav > div{{column-gap:20px !important}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none !important;transition:none !important}}}}
{css}
</style>
</head>
<body>
{content}
{script}
{creator.SCRIPT}
</body>
</html>
'''
    path = OUT + ('index.html' if slug == 'index' else slug + '.html')
    open(path, 'w', encoding='utf-8').write(doc)
    left = re.findall(r'\{\{[^}]*\}\}|<sc-|<dc-import|\.dc\.html|/_blob/|\[[A-Z][^\]<]{2,60}\]', doc)
    print(path, len(doc), 'LEFTOVERS:' if left else 'clean', left[:8])

def inject(s, active):
    s = re.sub(r'<dc-import name="Nav"[^>]*></dc-import>', nav(active), s)
    s = re.sub(r'<dc-import name="Footer"[^>]*></dc-import>', footer(), s)
    return s

# ---------- Home ----------
src = read('Main.dc.html'); s = body(src)
s = s.replace('<a class="btn" href="Thinking.dc.html" style="display: inline-flex; align-items: center; min-height: 48px; padding: 0 26px; border-radius: 999px; background: #0071e3; color: #fff; font-size: 17px; font-weight: 500">Explore my thinking</a>\n<a href="Building.dc.html" style="font-size: 17px; font-weight: 450">Discover my work ›</a>',
              '<a class="btn" href="/building" style="display: inline-flex; align-items: center; min-height: 48px; padding: 0 26px; border-radius: 999px; background: #0071e3; color: #fff; font-size: 17px; font-weight: 500">Discover my work</a>\n<a href="/manifesto" style="font-size: 17px; font-weight: 450">Read my manifesto ›</a>')
s = cut(s, '<section style="max-width: 1240px; margin: 0 auto; padding: 24px 24px 0">', '</section>')  # photo: later
s = s.replace('<div aria-hidden="true" style="flex: none; width: 64px; height: 64px; border-radius: 50%; background: #e8e8ed; display: flex; align-items: center; justify-content: center; font-size: 22px; font-weight: 600; color: #86868b">JS</div>',
              '<img src="/brand/wordmark-J-ink.svg" alt="" width="64" height="64" style="flex: none; width: 64px; height: 64px; padding: 12px; border-radius: 50%; background: #f5f5f7">')
s = s.replace('<section style="max-width: 1120px; margin: 0 auto; padding: 72px 24px 40px">', '<section style="max-width: 1120px; margin: 0 auto; padding: 48px 24px 40px">')
# Thinking, conversation and newsletter sections: later
s = cut(s, '<section style="max-width: 1120px; margin: 0 auto; padding: 140px 24px">\n<div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 24px">', '</section>')
s = cut(s, '<section style="max-width: 1120px; margin: 0 auto; padding: 140px 24px 80px">', '</section>')
i = s.index('<section aria-labelledby="curious"'); j = s.index('</section>', i) + len('</section>')
s = s[:i] + '<section aria-labelledby="sona-home" style="max-width: 1120px; margin: 0 auto; padding: 120px 24px 140px; font-family: Geist, system-ui, sans-serif">' + creator.sona_embed(SHARED, 'home', heading_id='sona-home') + '</section>' + s[j:]
# venture tiles: buttons open a native dialog
s = re.sub(r'onClick="\{\{o\.(\w+)\}\}"', r'data-open="\1"', s)
s = re.sub(r'<sc-if value="\{\{showModal\}\}".*?</sc-if>', '', s, flags=re.S)
mj = re.search(r'const V = (\{.*?\n    \});', src, re.S).group(1)
V = js(mj)
dialog = '''<dialog id="venture" aria-labelledby="vd-name" style="width: min(720px, calc(100% - 48px)); max-height: 90vh; padding: 56px; border: 0; border-radius: 32px; background: #fff; color: #1d1d1f; box-shadow: 0 40px 120px rgba(0,0,0,0.3); font-family: Geist, system-ui, sans-serif">
<button type="button" aria-label="Close" data-close style="position: absolute; top: 20px; right: 20px; width: 40px; height: 40px; border-radius: 50%; border: 0; background: #e8e8ed; color: #1d1d1f; cursor: pointer; display: flex; align-items: center; justify-content: center"><svg aria-hidden="true" width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M2 2l10 10M12 2L2 12"></path></svg></button>
<p id="vd-kind" style="margin: 0; font-family: 'Geist Mono', monospace; font-size: 12px; letter-spacing: 0.08em; color: #6e6e73"></p>
<h3 id="vd-name" style="margin: 16px 0 0; font-size: 44px; letter-spacing: -0.04em; font-weight: 700"></h3>
<p id="vd-q" style="margin: 24px 0 0; font-size: 28px; line-height: 1.2; letter-spacing: -0.02em; font-weight: 600"></p>
<p id="vd-d1" style="margin: 24px 0 0; font-size: 19px; line-height: 1.55; color: #424245"></p>
<p id="vd-d2" style="margin: 16px 0 0; font-size: 19px; line-height: 1.55; color: #424245"></p>
<div style="margin-top: 32px; display: flex; flex-wrap: wrap; gap: 20px; align-items: center">
<a id="vd-more" href="/building" style="font-size: 17px; font-weight: 500">Read more ›</a>
<span id="vd-url" style="font-size: 15px; color: #6e6e73"></span>
</div>
</dialog>'''
ANCH = {'sonaverse': 'sonaverse', 'lovesunny': 'love-sunny', 'mktg': 'mktgxploit', 'hummo': 'experiments', 'gomL': 'experiments'}
for k in V: V[k]['anchor'] = ANCH[k]
script = '<script>\nconst V=' + json.dumps(V, ensure_ascii=False) + ''';
const d=document.getElementById('venture');
document.querySelectorAll('[data-open]').forEach(b=>b.addEventListener('click',()=>{const v=V[b.dataset.open];
['kind','name'].forEach(f=>document.getElementById('vd-'+f).textContent=v[f]);
const q=document.getElementById('vd-q');q.textContent=v.question;q.style.color=v.color;
document.getElementById('vd-d1').textContent=v.desc;document.getElementById('vd-d2').textContent=v.desc2;
document.getElementById('vd-url').textContent=v.url;document.getElementById('vd-more').href='/building#'+v.anchor;d.showModal();}));
d.querySelector('[data-close]').addEventListener('click',()=>d.close());
d.addEventListener('click',e=>{if(e.target===d)d.close();});
</script>'''
# ---- design critique fixes (11 Dec 2026) ----
s = sub1(s, '>Discover my work</a>\n<a href="/manifesto" style="font-size: 17px; font-weight: 450">Read my manifesto ›</a>',
         '>See what I\'m building</a>\n<a href="' + html.escape(CONTACT['url']) + '" rel="noopener" style="font-size: 17px; font-weight: 450">' + html.escape(CONTACT['label']) + ' ↗</a>')
s = sub1(s, '<img src="/brand/wordmark-J-ink.svg" alt="" width="64" height="64" style="flex: none; width: 64px; height: 64px; padding: 12px; border-radius: 50%; background: #f5f5f7">',
         '<img src="' + SHARED['identity']['avatar'] + '" alt="Jules Saunders" width="72" height="72" style="flex: none; width: 72px; height: 72px; border-radius: 50%; object-fit: cover; background: #f5f5f7">')
s = sub1(s, '<p style="margin: 0; font-size: 28px; line-height: 1.3; letter-spacing: -0.02em; font-weight: 500">I\'m Jules Saunders.', '<p style="margin: 0; font-size: clamp(21px, 2.6vw, 28px); line-height: 1.3; letter-spacing: -0.02em; font-weight: 500">I\'m Jules Saunders.')
s = sub1(s, '<p style="margin: 0 0 20px; font-size: 17px; font-weight: 600; color: #e8590c">Intentional Progress</p>',
         '<p style="margin: 0 0 24px; font-family: \'Geist Mono\', monospace; font-size: 13px; letter-spacing: 0.16em; color: #6e6e73">INTENTIONAL PROGRESS</p>')
s = sub1(s, 'font-weight: 700">The future is ours to design.</h2>', 'font-weight: 700">Change is inevitable. <span style="color: #86868b">Progress is not.</span></h2>')
# venture tiles: content flows from the top so marks and names line up; text never runs under "+"; practice tile closes the grid
s = sub1(s, 'display: flex; flex-direction: column; justify-content: space-between">', 'display: flex; flex-direction: column; justify-content: flex-start; gap: 32px">', 4)
s = sub1(s, 'display: flex; flex-direction: column; justify-content: space-between; overflow: hidden">', 'display: flex; flex-direction: column; justify-content: flex-start; gap: 32px; overflow: hidden">')
s = sub1(s, 'min-height: 420px', 'min-height: 360px', 2)
s = sub1(s, '<p style="margin: 12px 0 0; font-size: 19px; line-height: 1.4; color: #a1a1a6">', '<p style="margin: 12px 0 0; padding-right: 44px; font-size: 19px; line-height: 1.4; color: #a1a1a6">', 4)
s = sub1(s, '<p style="margin: 12px 0 0; max-width: 520px; font-size: 21px;', '<p style="margin: 12px 0 0; max-width: 520px; padding-right: 44px; font-size: 21px;')
s = sub1(s, 'EXPERIMENT · GAME OF MY LIFE', 'EXPERIMENT · LIVE')
s = sub1(s, 'grid-column: span 2; min-height: 300px', 'grid-column: 1 / -1; min-height: 260px')
s = sub1(s, '>Working together</a>\n</article>', '>How we could work together</a>\n</article>')
s = sub1(s, 'font-size: 19px; font-weight: 500">Explore my work ›</a>', 'font-size: 19px; font-weight: 500">See what I\'m building ›</a>')
# "What could we create together?": one contact action; stages link to their tab
s = sub1(s, '<p style="margin: 28px 0 0; font-size: 26px; line-height: 1.3; letter-spacing: -0.015em; font-weight: 500; color: #86868b">From the first question to the working product.</p>\n', '')
for st in ['Discover', 'Design', 'Realise', 'Evolve']:
    s = sub1(s, f'<li style="padding: 10px 16px; border-radius: 999px; background: #fff; font-size: 15px; font-weight: 500">{st}</li>',
             f'<li><a class="stage" href="/working-together#{st.lower()}">{st}</a></li>')
s = sub1(s, '<p style="margin: 16px 0 0"><a class="btn" href="WorkingTogether.dc.html" style="display: inline-flex; align-items: center; min-height: 48px; padding: 0 26px; border-radius: 999px; background: #0071e3; color: #fff; font-size: 17px; font-weight: 500">Working together</a></p>',
         '<p style="margin: 16px 0 0; display: flex; flex-wrap: wrap; align-items: center; gap: 16px 28px">' + contact_btn() + '<a href="/working-together" style="font-size: 17px; font-weight: 500">How we could work together ›</a></p>')

# ---- one-pager alignment (16 Dec 2026) ----
s = sub1(s, 'turn ideas into reality.</span></p>\n</div>\n<aside',
         'turn ideas into reality.</span></p>\n<p class="cred" style="margin: 20px 0 0; font-size: 17px; line-height: 1.55; color: #424245">' + CRED + ' <span style="color: #6e6e73">' + CRED_SOFT + '</span></p></div>\n</div>\n<aside')
s = sub1(s, '<p style="margin: 0; font-size: clamp(21px, 2.6vw, 28px); line-height: 1.3; letter-spacing: -0.02em; font-weight: 500">I\'m Jules Saunders.',
         '<div><p style="margin: 0; font-size: clamp(21px, 2.6vw, 28px); line-height: 1.3; letter-spacing: -0.02em; font-weight: 500">I\'m Jules Saunders.')
# venture tiles: the real marks
for name, k in [('Sonaverse', 'sonaverse'), ('Love Sunny', 'lovesunny'), ('Hummo', 'hummo'), ('Kybernaut', 'kybernaut'), ('mktgXploit', 'mktgxploit')]:
    s, n = re.subn(r'<span aria-hidden="true" style="display: block; width: 44px; height: 44px;[^"]*"></span>(\s*<h3[^>]*>' + re.escape(name) + '</h3>)',
                   lambda m: f'<img src="{ICON[k]}" alt="" width="48" height="48" style="display: block; width: 48px; height: 48px; object-fit: contain; border-radius: 10px; margin-bottom: 24px">' + m.group(1), s)
    assert n == 1, name
s = sub1(s, '<h3 style="margin: 24px 0 0; font-size: 48px; letter-spacing: -0.04em; font-weight: 700">Daring Exploit</h3>',
         '<h3 style="margin: 24px 0 0; display: flex; align-items: center; gap: 16px; font-size: 48px; letter-spacing: -0.04em; font-weight: 700"><img src="' + ICON['daringexploit'] + '" alt="" width="48" height="48" style="width: 48px; height: 48px">Daring Exploit</h3>')
# "What could we create together?": no service stages here; client work is described at Daring Exploit
s, n = re.subn(r'<ol aria-label="How an engagement can unfold"[^>]*>.*?</ol>\n?', '', s, flags=re.S)
assert n == 1
V['gomL']['url'] = 'kybernaut.app'; V['hummo']['url'] = 'gethummo.com'
script = script.replace("const V=", "const V=", 1)
script = '<script>\nconst V=' + json.dumps(V, ensure_ascii=False) + script[script.index(';\nconst d='):]
s = inject(s, 'home') + dialog
css = styles(src) + creator.SONA_CSS + HOME_CSS + '\n.stage{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;background:#fff;color:#1d1d1f;font-size:15px;font-weight:500}.stage:hover{background:#1d1d1f;color:#fff;text-decoration:none}' + '\ndialog::backdrop{background:rgba(0,0,0,0.45);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px)}\ndialog[open]{animation:rise .5s cubic-bezier(.2,.8,.2,1) both}'
page('index', 'Jules Saunders: founder, designer, technologist', 'The future is a design opportunity. Jules Saunders is a founder, designer and technologist exploring what becomes possible when human creativity leads and technology enables.', css, fix(s), script)

# ---------- Building ----------
src = read('Building.dc.html'); s = body(src)
segs = [('all', 'Everything'), ('v', 'Ventures'), ('e', 'Products and experiments'), ('p', 'Practice')]
seg_html = ''.join(f'<button class="seg" type="button" data-seg="{i}" aria-pressed="{"true" if i=="all" else "false"}">{l}</button>' for i, l in segs)
s = re.sub(r'<sc-for list="\{\{segs\}\}".*?</sc-for>', seg_html, s, flags=re.S)
s = s.replace('<sc-if value="{{showV}}" hint-placeholder-val="{{ true }}">', '<div data-group="v">', 1)
s = s.replace('<sc-if value="{{showE}}" hint-placeholder-val="{{ true }}">\n<div style="padding: 100px 0; border-top: 1px solid #d2d2d7">', '<div data-group="e"><div id="experiments" style="padding: 100px 0; border-top: 1px solid #d2d2d7">', 1)
s = s.replace('<sc-if value="{{showP}}" hint-placeholder-val="{{ true }}">', '<div data-group="p">', 1)
s = s.replace('</sc-if>', '</div>')
s = s.replace('flex-direction: row-reverse', 'flex-direction: row')
s = re.sub(r'<figure style="flex: 1 1 440px;.*?</figure>\s*', '', s, flags=re.S)  # product imagery: later
s = s.replace('<div style="flex: 1 1 440px; display: flex; flex-direction: column; gap: 24px">', '<div style="flex: 1 1 440px; max-width: 760px; display: flex; flex-direction: column; gap: 24px">')
s = s.replace('<span style="padding: 8px 14px; border-radius: 999px; background: #f5f5f7; font-size: 14px; font-weight: 500">[Your role]</span>\n', '')
s = s.replace('<a href="#" style="font-size: 17px; font-weight: 500; color: #6e6e73">Case study, coming soon</a>\n', '')
s = s.replace('<a href="Subscribe.dc.html" style="font-size: 17px; font-weight: 500">Follow its progress ›</a>\n', '')
s = s.replace('<a href="About.dc.html" style="font-size: 19px; font-weight: 500; color: #2997ff">More about my background ›</a>\n', '<a href="' + html.escape(CONTACT['url']) + '" rel="noopener" style="font-size: 19px; font-weight: 500; color: #2997ff">' + html.escape(CONTACT['label']) + ' ↗</a>\n')
s = s.replace('aria-labelledby="v0"', 'id="sonaverse" aria-labelledby="v0"').replace('aria-labelledby="v1"', 'id="love-sunny" aria-labelledby="v1"').replace('aria-labelledby="v2"', 'id="mktgxploit" aria-labelledby="v2"')
s = s.replace('<article style="margin: 0 0 120px; padding: 64px; border-radius: 32px; background: #f5f5f7;', '<article id="daring-exploit" style="margin: 0 0 120px; padding: 64px; border-radius: 32px; background: #f5f5f7;')
# ---- design critique fixes (11 Dec 2026) ----
s = sub1(s, '''<div style="margin-top: 64px; display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 24px 64px; font-size: 19px; line-height: 1.55; color: #424245">
<p style="margin: 0">For me, these are not separate disciplines. They are all part of the process of design.</p>
<p style="margin: 0">These are some of the businesses, products and experiments through which I'm exploring what is possible.</p>
</div>''', '<p style="margin: 56px 0 0; max-width: 760px; font-size: 19px; line-height: 1.55; color: #424245">For me, these are not separate disciplines. They are all part of the process of design. Below are some of the businesses, products and experiments through which I\'m exploring what is possible.</p>')
s = sub1(s, 'font-size: 12px; color: #e8590c">0', 'font-size: 12px; color: #c2410c">0', 6)
s = sub1(s, '<span style="padding: 8px 14px; border-radius: 999px; background: #f5f5f7; font-size: 14px; font-weight: 500">Co-founder</span>\n', '')
s = sub1(s, '<div role="group" aria-label="Show" style="display: inline-flex; flex-wrap: wrap;', '<div class="segs" role="group" aria-label="Show" style="display: inline-flex; flex-wrap: nowrap; max-width: 100%; overflow-x: auto;')
s = sub1(s, '>Explore working together</a>', '>How we could work together</a>')
s = sub1(s, '<span style="color: #1d8a3a">● IN DEVELOPMENT', '<span style="color: #1a7531">● IN DEVELOPMENT')

# ---- one-pager alignment (16 Dec 2026) ----
s = sub1(s, 'gameofyourlife.net ↗</a>', 'kybernaut.app ↗</a>')
s = sub1(s, 'href="https://gameofyourlife.net"', 'href="https://kybernaut.app"')
s = sub1(s, '<p style="margin: 0; font-size: 17px; line-height: 1.55; color: #424245">It is an exploration of reliability, simplicity and confidence as fundamental qualities of good design.</p>\n',
         '<p style="margin: 0; font-size: 17px; line-height: 1.55; color: #424245">It is an exploration of reliability, simplicity and confidence as fundamental qualities of good design.</p>\n<p style="margin: 0"><a href="https://gethummo.com" rel="noopener" style="font-size: 17px; font-weight: 500">gethummo.com ↗</a></p>\n')
s = inject(s, 'building')
css = styles(src) + '''
.seg{min-height:36px;padding:0 16px;border-radius:999px;border:0;font:inherit;font-size:14px;font-weight:500;cursor:pointer;background:transparent;color:#424245}
.seg[aria-pressed="true"]{background:#fff;color:#1d1d1f;box-shadow:0 1px 4px rgba(0,0,0,0.12)}
.seg{flex:none;white-space:nowrap}@media (max-width:600px){.seg{min-height:44px}}.segs{scrollbar-width:none}.segs::-webkit-scrollbar{display:none}
[data-group][hidden]{display:none}
@media (max-width:600px){#daring-exploit{padding:40px 28px !important}}'''
script = '''<script>
const segs=document.querySelectorAll('[data-seg]');
segs.forEach(b=>b.addEventListener('click',()=>{const id=b.dataset.seg;
segs.forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'));
document.querySelectorAll('[data-group]').forEach(g=>g.hidden=!(id==='all'||g.dataset.group===id));}));
</script>'''
page('building', 'Building: ventures, products and experiments · Jules Saunders', 'Sonaverse, Love Sunny, mktgXploit, Hummo, Kybernaut and Daring Exploit: the businesses, products and experiments through which Jules Saunders explores what is possible.', css, fix(s), script)

# ---------- Working together ----------
src = read('WorkingTogether.dc.html'); s = body(src)
S = js(re.search(r'const S = (\[.*?\n    \]);', src, re.S).group(1))
tabs = ''.join(f'<button class="tab" role="tab" type="button" id="tab-{i}" aria-controls="panel" aria-selected="{"true" if i==0 else "false"}" tabindex="{0 if i==0 else -1}" data-tab="{i}"><span style="display: block; font-family: \'Geist Mono\', monospace; font-size: 12px; letter-spacing: 0.08em; color: #6e6e73">0{i+1}</span><span style="display: block; margin-top: 6px">{x["name"]}</span></button>' for i, x in enumerate(S))
s = re.sub(r'<sc-for list="\{\{stages\}\}".*?</sc-for>', tabs, s, flags=re.S)
s = s.replace('<div class="panel" role="tabpanel"', '<div class="panel" id="panel" role="tabpanel" aria-labelledby="tab-0"')
s = s.replace('color: {{cur.color}}">{{cur.lead}}', 'color: #1d1d1f" id="p-lead">' + S[0]['lead']).replace('<p style="margin: 24px 0 0; font-size: 21px; line-height: 1.5; color: #424245">{{cur.desc}}', '<p id="p-desc" style="margin: 24px 0 0; font-size: 21px; line-height: 1.5; color: #424245">' + S[0]['desc'])
s = s.replace('<p style="margin: 0; font-size: clamp(36px, 4.4vw, 56px); line-height: 1.04; letter-spacing: -0.04em; font-weight: 700; color: #1d1d1f" id="p-lead">', '<p id="p-lead" style="margin: 0; font-size: clamp(36px, 4.4vw, 56px); line-height: 1.04; letter-spacing: -0.04em; font-weight: 700; color: #1d1d1f">')
LI = '<li style="padding: 14px 0; border-top: 1px solid #e8e8ed; font-size: 19px; font-weight: 500">'
s = re.sub(r'<ul style="list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 0">\s*<sc-for.*?</sc-for>\s*</ul>',
           '<ul id="p-items" style="list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 0">' + ''.join(LI + i + '</li>' for i in S[0]['items']) + '</ul>', s, flags=re.S)
s = re.sub(r'<div aria-hidden="true" style="margin-top: 48px; aspect-ratio: 4 / 5;.*?</div>\n', '', s, flags=re.S)  # photo: later
s = s.replace('<a class="btn" href="Contact.dc.html" style="display: inline-flex; align-items: center; min-height: 52px; padding: 0 30px; border-radius: 999px; background: #0071e3; color: #fff; font-size: 17px; font-weight: 500">Get in touch</a>\n<a href="#" style="font-size: 17px; font-weight: 500; color: #2997ff">Visit Daring Exploit ↗</a>',
              contact_btn(17, 52) + '<span style="flex-basis: 100%; font-size: 15px; color: #a1a1a6">Opens the contact form at Daring Exploit, my professional practice. I reply personally.</span>')
# ---- design critique fixes (11 Dec 2026) ----
s = sub1(s, '<span style="color: #e8590c">what\'s next.</span>', '<span style="' + GRADIENT + '">what\'s next.</span>')
s = sub1(s, '<div role="tablist" aria-label="Ways I can help" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));', '<div class="tabs" role="tablist" aria-label="Ways I can help" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));')

# ---- one-pager alignment (16 Dec 2026) ----
# Hero: lead, credibility line and the stage portrait side by side
i = s.index('<div style="margin-top: 64px; display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 24px 64px">')
j = s.index('</section>', i); k = s.rindex('</div>', i, j)
s = s[:i] + """<div class="wt-hero">
<div style="display: flex; flex-direction: column; gap: 28px">
<p style="margin: 0; font-size: clamp(21px, 2.2vw, 24px); line-height: 1.4; letter-spacing: -0.01em; font-weight: 500">I work with ambitious people and organisations who want to explore new opportunities, develop distinctive propositions and turn ideas into commercially valuable products and experiences.</p>
<p class="cred" style="margin: 0; padding-top: 28px; border-top: 1px solid #d2d2d7; font-size: 19px; line-height: 1.5; font-weight: 500; color: #1d1d1f">""" + CRED + """ <span style="color: #6e6e73">""" + CRED_SOFT + """</span></p>
<div style="display: flex; flex-direction: column; gap: 16px; font-size: 17px; line-height: 1.6; color: #424245">
<p style="margin: 0">My experience spans entrepreneurship, strategic design, product leadership and technology. I am equally comfortable exploring the future of a business and working through the details of the product that could help realise it.</p>
<p style="margin: 0">I bring these capabilities together through <a href="https://daringexploit.com" rel="noopener" style="color: #1d1d1f; font-weight: 600">Daring Exploit</a>, my independent professional practice.</p>
</div>
</div>
<img class="wt-portrait" src="/creators/kybernaut/portrait.jpg" alt="Jules Saunders speaking on stage" width="792" height="990">
""" + s[k:]
# Client work: one clear hand-off to Daring Exploit (services are described there, not here)
DE = 'https://daringexploit.com'
card = ('<div class="de-card"><img src="' + ICON['daringexploit'] + '" alt="" width="64" height="64"><div>'
        '<p style="margin: 0 0 12px; font-family: \'Geist Mono\', monospace; font-size: 12px; letter-spacing: 0.08em; color: #6e6e73">DARING EXPLOIT · AI PRODUCT STUDIO</p>'
        '<h3>A small number of select engagements.</h3>'
        '<p>Daring Exploit is where I take on client work, holding AI branding and positioning, product design and innovation, and user engagement and delivery in one pair of hands, from first spark to shipped product.</p>'
        '<div class="de-actions"><a class="btn" href="' + DE + '" rel="noopener"' + creator.track('Project Click', project='daringexploit', placement='working_handoff') + ' style="display: inline-flex; align-items: center; gap: 6px; min-height: 48px; padding: 0 26px; border-radius: 999px; background: #0071e3; color: #fff; font-size: 17px; font-weight: 500">Visit Daring Exploit <span aria-hidden="true">↗</span></a>'
        '<a href="' + DE + '/how-we-work" rel="noopener" style="font-size: 17px; font-weight: 500">See how I work there ›</a></div>'
        '</div></div>')
i = s.index('<div style="margin-top: 80px; border-radius: 32px; background: #fff; padding: 16px 16px 0">')
j = s.index('</section>', i); k = s.rindex('</div>', i, j)
s = s[:i] + card + '\n' + s[k:]
s = sub1(s, 'That\'s where I can help.</p>', 'That\'s where Daring Exploit comes in.</p>')
# "I build, not just advise." before "How I work."
i = s.index('<section style="max-width: 1120px; margin: 0 auto; padding: 140px 24px">\n<div style="display: flex; flex-wrap: wrap; gap: 48px 80px">')
s = s[:i] + ventures_row() + s[i:]
# Direct email under the contact button
s = sub1(s, 'Opens the contact form at Daring Exploit, my professional practice. I reply personally.</span>',
         'Opens the contact form at Daring Exploit, my professional practice. Or email ' + email_link('#f5f5f7') + '. I reply personally.</span>')
s = inject(s, 'working')
css = styles(src) + '''
''' + WT_CSS
script = ''
page('working-together', 'Working together · Jules Saunders', 'From the first question to the working product. Jules Saunders works with ambitious people and organisations through Daring Exploit, his independent professional practice.', css, fix(s), script)

# ---------- Manifesto ----------
src = read('Manifesto.dc.html'); s = body(src)
VARS = {'bg': '--bg', 'ink': '--ink', 'soft': '--soft', 'muted': '--muted', 'line': '--line', 'link': '--link'}
for k, v in VARS.items(): s = s.replace('{{' + k + '}}', f'var({v})')
words = len(re.sub(r'<[^>]+>', ' ', s.split('<article')[1].split('</article>')[0]).split())
mins = max(1, -(-words // 200))
s = s.replace('MANIFESTO · [x] MIN READ', f'MANIFESTO · {mins} MIN READ')
s = s.replace('onClick="{{toggle}}" aria-pressed="{{darkPressed}}"', 'id="mode" aria-pressed="false"').replace('{{modeLabel}}', 'Dark reading')
s = s.replace('onClick="{{share}}"', 'id="share"').replace('{{shareLabel}}', 'Copy link')
s = s.replace('<img src="{{signSrc}}"', '<img id="sign" src="/brand/wordmark-first-ink.svg"')
s = s.replace('<span style="font-size: 15px; color: var(--muted)">Jules Saunders · [Month Year]</span>', '<span style="font-size: 15px; color: var(--muted)">Jules Saunders</span>')
s = re.sub(r'<div style="margin-top: 80px; padding-top: 32px; border-top: 1px solid var\(--line\);.*?</div>', '<div style="margin-top: 80px; padding-top: 32px; border-top: 1px solid var(--line); display: flex; flex-wrap: wrap; gap: 16px 32px; font-size: 17px">\n<a href="/building" style="color: var(--link)">See what I\'m building ›</a>\n<a href="/working-together" style="color: var(--link)">Working together ›</a>\n</div>', s, flags=re.S)
s = s.replace('<main class="mf"', '<main class="mf" id="main"')
# ---- design critique fixes (11 Dec 2026) ----
s = sub1(s, '<div style="margin-top: 56px; display: flex; flex-direction: column; gap: 8px">\n<img id="sign"', '<div style="margin-top: 56px; display: flex; flex-direction: column; align-items: flex-start; gap: 8px">\n<img id="sign"')
s = sub1(s, '<a href="/working-together" style="color: var(--link)">Working together ›</a>\n', '<a href="/working-together" style="color: var(--link)">How we could work together ›</a>\n<a href="' + html.escape(CONTACT['url']) + '" rel="noopener" style="color: var(--link)">' + html.escape(CONTACT['label']) + ' ↗</a>\n')
s = inject(s, 'manifesto')
css = styles(src) + '''
.mf{--bg:#fff;--ink:#1d1d1f;--soft:#424245;--muted:#6e6e73;--line:#d2d2d7;--link:#0066cc}
.mf.dark{--bg:#000;--ink:#f5f5f7;--soft:#d2d2d7;--muted:#a1a1a6;--line:#333336;--link:#2997ff}'''
script = '''<script>
const mf=document.getElementById('main'),mode=document.getElementById('mode'),share=document.getElementById('share'),sign=document.getElementById('sign');
mode.addEventListener('click',()=>{const d=mf.classList.toggle('dark');mode.setAttribute('aria-pressed',d);mode.textContent=d?'Light reading':'Dark reading';
sign.src=d?'/brand/wordmark-first-white.svg':'/brand/wordmark-first-ink.svg';});
share.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(location.href);share.textContent='Link copied';}catch(e){share.textContent=location.href;}
setTimeout(()=>share.textContent='Copy link',2400);});
</script>'''
page('manifesto', 'Manifesto: the future is a design opportunity · Jules Saunders', 'Technology gives us the means. We must provide the intention. A manifesto by Jules Saunders.', css, fix(s), script)

# ---------- 404 ----------
s = inject('<main style="max-width: 1120px; margin: 0 auto; padding: 160px 24px; font-family: Geist, system-ui, sans-serif; color: #1d1d1f"><p style="margin: 0 0 24px; font-family: \'Geist Mono\', monospace; font-size: 13px; letter-spacing: 0.16em; color: #6e6e73">404</p><h1 style="margin: 0; font-size: clamp(48px, 7vw, 96px); line-height: 1; letter-spacing: -0.05em; font-weight: 700">Not designed yet. <span style="color: #86868b">But it might be soon.</span></h1><p style="margin: 40px 0 0; font-size: 21px"><a href="/" style="color: #0066cc; text-decoration: none">Back to the home page ›</a></p></main><div style="font-family: Geist, system-ui, sans-serif"><dc-import name="Footer"></dc-import></div>', '')
s = '<div style="font-family: Geist, system-ui, sans-serif; color: #1d1d1f; -webkit-font-smoothing: antialiased">' + nav('') + '</div>' + s.split('</main>',1)[0].split('<main',1)[0] + '<main' + s.split('<main',1)[1]
page('404', 'Not found · Jules Saunders', 'This page has not been designed yet.', 'body{margin:0}', fix(s))

# ---------- Creator landing pages (/kybernaut, ...) and /privacy ----------
subprocess.run(['python3', 'creator.py'], check=True)
# /privacy belongs to the main site, so it gets the main navigation and footer (design critique, 11 Dec 2026)
pp = open(OUT + 'privacy.html', encoding='utf-8').read()
CHROME_CSS = ('.js-nav a{text-decoration:none;transition:color .2s ease}.js-nav a.nl:hover{color:#1d1d1f !important}'
              '.js-foot a{color:#424245;text-decoration:none}.js-foot a:hover{color:#1d1d1f;text-decoration:underline}'
              '.skip{position:absolute;left:16px;top:-60px;z-index:100;padding:12px 18px;border-radius:999px;background:#1d1d1f;color:#fff;font:500 15px Geist,system-ui,sans-serif;text-decoration:none}.skip:focus{top:12px}'
              '@media (max-width:600px){.js-foot a{display:inline-block;padding:12px 0;min-width:44px}.js-foot div[style*="flex-direction: column"]{gap:0 !important}.js-nav nav > div{column-gap:20px !important}}')
pp = pp.replace('</head>', '<style>' + CHROME_CSS + '</style>\n</head>', 1)
pp = re.sub(r'<header class="top">.*?</header>', lambda m: nav(''), pp, count=1, flags=re.S)
pp = re.sub(r'<footer class="foot">.*?</footer>', lambda m: '<div style="font-family: Geist, system-ui, sans-serif">' + footer() + '</div>', pp, count=1, flags=re.S)
pp = sub1(pp, '<main class="wrap"', '<main id="main" class="wrap"')
open(OUT + 'privacy.html', 'w', encoding='utf-8').write(pp)

# sitemap.xml and robots.txt, from the site address in creators/shared.json
pages = ['/', '/building', '/working-together', '/manifesto'] + ['/' + f[:-5] for f in sorted(os.listdir('creators')) if f.endswith('.json') and f != 'shared.json'] + ['/privacy']
open(OUT + 'sitemap.xml', 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SHARED["site"]}{p}</loc></url>\n' for p in pages) + '</urlset>\n')
open(OUT + 'robots.txt', 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\n\nSitemap: {SHARED["site"]}/sitemap.xml\n')
