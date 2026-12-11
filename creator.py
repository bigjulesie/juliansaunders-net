"""Creator landing pages: one template, one config per product.

    python3 creator.py            # builds every creators/*.json (except shared.json) and /privacy
    python3 creator.py kybernaut  # builds one page

Shared sections (identity, Intentional Progress, other projects, social profiles,
subscription, commercial proposition, sona) come from creators/shared.json.
The product's introduction, story and imagery come from creators/<slug>.json.

Anything that is not yet working is left out rather than shown inactive:
- a social profile with an empty "url" is not listed
- the subscription form appears only once shared.json "subscribe.action" is set
- the sona section appears only on a page whose config sets "sona": true (the home page carries it already)
- a portrait, story media or project image appears only once its "src"/"image" is set
Needs no other files: the page stands on its own (fonts, wordmarks in /brand, images in /creators/<slug>/).
"""
import json, os, sys, html

ROOT = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(ROOT, 'creators')
OUT = os.path.join(ROOT, 'public')
e = lambda s: html.escape(str(s), quote=True)


def load(name):
    with open(os.path.join(CFG, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


def track(name, **data):
    """Analytics attributes, read by the one delegated listener in SCRIPT."""
    a = f' data-track="{e(name)}"'
    if data:
        a += f" data-track-data='{e(json.dumps(data))}'"
    return a


def ext(url):
    return url.startswith('http')


def link_attrs(url):
    return f'href="{e(url)}"' + (' rel="noopener"' if ext(url) else '')


def mark(p, size=14):
    radius = {'circle': '50%', 'square': '3px', 'squircle': '30%', 'pill': '999px', 'ring': '50%'}.get(p.get('mark'), '50%')
    w = size * 1.6 if p.get('mark') == 'pill' else size
    fill = f'border: 2px solid {p["color"]}' if p.get('mark') == 'ring' else f'background: {p["color"]}'
    return f'<span class="mark" aria-hidden="true" style="width: {w:g}px; height: {size}px; border-radius: {radius}; {fill}"></span>'


def img(src, alt, w, h, cls, eager=False):
    load_attr = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img class="{cls}" src="{e(src)}" alt="{e(alt)}" width="{w}" height="{h}" {load_attr}>'


# ---------------------------------------------------------------- sections

def header(c):
    product = (f'<a class="top-link" {link_attrs(c["product_url"])}{track("Project Click", project=c["product"], placement="header")}>{e(c["product_name"])} <span aria-hidden="true">↗</span></a>'
               if c.get('product_url') else '')
    return f'''<header class="top">
<div class="wrap top-in">
<a href="/" class="brand"{track('Home Click', placement='header')}><img src="/brand/wordmark-jules-ink.svg" alt="Jules Saunders" width="200" height="30"></a>
{product}
</div>
</header>'''


def intro(c, s):
    i = c['intro']; p = i.get('portrait') or {}
    has_p = bool(p.get('src'))
    portrait = (f'<figure class="portrait">{img(p["src"], p.get("alt") or s["identity"]["name"], p["width"], p["height"], "portrait-img", eager=True)}</figure>' if has_p else '')
    return f'''<section class="intro{' has-portrait' if has_p else ''}" aria-labelledby="intro-title">
<div class="wrap intro-grid">
<div class="intro-text">
<p class="eyebrow">{e(i["eyebrow"]).upper()}</p>
<h1 id="intro-title" class="display">{e(i["title"])} <span class="sunrise">{e(i["title_accent"])}</span></h1>
<p class="lede">{e(i["body"])}</p>
<p class="kicker">{e(i["kicker"])}</p>
<div class="actions">
<a class="btn" href="#follow"{track('CTA Click', cta='follow', placement='intro')}>Follow my thinking</a>
<a class="more" href="#projects"{track('CTA Click', cta='work', placement='intro')}>See what else I'm building <span aria-hidden="true">›</span></a>
</div>
</div>
{portrait}
</div>
</section>'''


def story(c):
    st = c['story']; m = st.get('media') or {}
    media = ''
    if m.get('src'):
        if m.get('type') == 'video':
            media = (f'<figure class="shot"><video src="{e(m["src"])}" poster="{e(m.get("poster", ""))}" width="{m["width"]}" height="{m["height"]}" '
                     f'controls muted playsinline preload="none" aria-label="{e(m.get("alt", ""))}"></video></figure>')
        else:
            media = f'<figure class="shot">{img(m["src"], m.get("alt", ""), m["width"], m["height"], "shot-img")}</figure>'
    paras = ''.join(f'<p>{e(t)}</p>' for t in st['body'])
    links = ''.join(
        f'<a class="{"btn" if l.get("primary") else "more"}" {link_attrs(l["url"])}{track(l["track"], **l.get("data", {}))}>{e(l["label"])} <span aria-hidden="true">{"↗" if ext(l["url"]) else "›"}</span></a>'
        for l in st['links'])
    return f'''<section class="story" aria-labelledby="story-title">
<div class="wrap">
<p class="eyebrow">{e(st["eyebrow"]).upper()}</p>
<h2 id="story-title" class="h2">{e(st["title"])} <span class="soft">{e(st["title_soft"])}</span></h2>
<div class="story-grid">
<div class="prose">{paras}</div>
</div>
{media}
<div class="actions">{links}</div>
</div>
</section>'''


def philosophy(s):
    p = s['philosophy']
    paras = ''.join(f'<p>{e(t)}</p>' for t in p['body'])
    return f'''<section class="philosophy" aria-labelledby="ip-title">
<div class="wrap">
<p class="eyebrow">{e(p["eyebrow"]).upper()}</p>
<h2 id="ip-title" class="h2">{e(p["title"])} <span class="soft">{e(p["title_soft"])}</span></h2>
<p class="statement">{e(p["lead"])}</p>
<div class="two-col">{paras}</div>
{f'<p class="close">{e(p["close"])}</p>' if p.get("close") else ''}
<p class="actions"><a class="more" href="{e(p["cta"]["url"])}"{track('Manifesto Click', placement='philosophy')}>{e(p["cta"]["label"])} <span aria-hidden="true">›</span></a></p>
</div>
</section>'''


def project_link(p, placement):
    if p.get('url'):
        host = p['url'].split('//', 1)[-1].rstrip('/')
        return f'<a class="more" {link_attrs(p["url"])}{track("Project Click", project=p["id"], placement=placement)}>{e(host)} <span aria-hidden="true">↗</span></a>'
    return f'<span class="status">{e(p.get("status", ""))}</span>' if p.get('status') else ''


def projects(c, s):
    pr = s['projects']
    items = [p for p in pr['items'] if p['id'] != c['product']]
    feat = next((p for p in items if p.get('featured')), None)
    rest = [p for p in items if p is not feat]
    out = f'''<section class="projects" id="projects" aria-labelledby="pr-title">
<div class="wrap">
<h2 id="pr-title" class="h2">{e(pr["title"])}</h2>
<p class="lede narrow">{e(c["product_name"])} {e(pr["intro"])}</p>
'''
    if feat:
        shot = (f'<figure class="feature-shot">{img(feat["image"], feat["name"] + " product screenshot", feat.get("image_w", 1600), feat.get("image_h", 1000), "shot-img")}</figure>' if feat.get('image') else '')
        out += f'''<article class="feature{' has-shot' if shot else ''}" aria-labelledby="p-{feat["id"]}" style="--accent: {feat["color"]}">
<div class="feature-text">
<p class="tag">{mark(feat, 18)}VENTURE · CO-FOUNDER</p>
<h3 id="p-{feat["id"]}" class="feature-name">{e(feat["name"])}</h3>
<p class="feature-desc">{e(feat["desc"])}</p>
{project_link(feat, "projects")}
</div>
{shot}
</article>
'''
    out += '<ul class="plist" role="list">'
    for p in rest:
        shot = (f'<figure class="pshot">{img(p["image"], p["name"] + " product screenshot", p.get("image_w", 1200), p.get("image_h", 800), "shot-img")}</figure>' if p.get('image') else '')
        out += f'''<li class="pitem" style="--accent: {p["color"]}">
{shot}<h3 class="pname">{mark(p)}{e(p["name"])}</h3>
<p class="pdesc">{e(p["desc"])}</p>
{project_link(p, "projects")}
</li>'''
    out += '</ul>\n</div>\n</section>'
    return out


SOCIAL_ICON = {
    'linkedin': '<path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.75h4v11H3zM9.5 9.75h3.8v1.5h.06c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.77 2.65 4.77 6.1v5.45h-4v-4.83c0-1.15-.02-2.63-1.6-2.63-1.6 0-1.85 1.25-1.85 2.55v4.91h-4z"/>',
    'x': '<path d="M17.53 3h3.07l-6.7 7.66L21.8 21h-6.17l-4.83-6.32L5.27 21H2.2l7.17-8.2L1.8 3h6.33l4.37 5.77zm-1.08 16.17h1.7L7.62 4.74H5.8z"/>',
    'instagram': '<path d="M12 2.2c3.2 0 3.58 0 4.84.07 3.25.15 4.77 1.7 4.92 4.92.06 1.27.07 1.64.07 4.85s0 3.58-.07 4.84c-.15 3.23-1.66 4.77-4.92 4.92-1.26.06-1.64.07-4.84.07s-3.59 0-4.85-.07c-3.26-.15-4.77-1.7-4.92-4.92C2.17 15.6 2.16 15.2 2.16 12s0-3.58.07-4.85C2.38 3.92 3.9 2.38 7.15 2.23 8.42 2.17 8.8 2.16 12 2.16zM12 0C8.74 0 8.33 0 7.05.07 2.7.27.27 2.69.07 7.05 0 8.33 0 8.74 0 12s0 3.67.07 4.95c.2 4.36 2.62 6.78 6.98 6.98C8.33 24 8.74 24 12 24s3.67 0 4.95-.07c4.35-.2 6.78-2.62 6.98-6.98.06-1.28.07-1.69.07-4.95s0-3.67-.07-4.95c-.2-4.35-2.62-6.78-6.98-6.98C15.67 0 15.26 0 12 0zm0 5.84a6.16 6.16 0 1 0 0 12.32 6.16 6.16 0 0 0 0-12.32zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.85a1.44 1.44 0 1 0 0 2.88 1.44 1.44 0 0 0 0-2.88z"/>',
    'substack': '<path d="M22.54 8.24H1.46V5.4h21.08zM1.46 10.81V24L12 18.11 22.54 24V10.81zM22.54 0H1.46v2.84h21.08z"/>',
    'youtube': '<path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6z"/>',
}


def socials(s):
    return [x for x in s['social'] if x.get('url')]


def follow(s):
    f = s['follow']; sub = s['subscribe']
    links = ''.join(
        f'<li><a class="social" {link_attrs(x["url"])}{track("Social Click", network=x["id"], placement="follow")}>'
        f'<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="currentColor">{SOCIAL_ICON.get(x["id"], "")}</svg>'
        f'<span class="social-label">{e(x["label"])}</span>'
        + (f'<span class="social-handle">{e(x["handle"])}</span>' if x.get('handle') else '') +
        '<span class="social-arrow" aria-hidden="true">↗</span></a></li>'
        for x in socials(s))
    form = ''
    if sub.get('action'):
        form = f'''<form class="subscribe" method="post" action="{e(sub["action"])}" data-subscribe>
<h3 class="sub-name">{e(sub["name"])}</h3>
<p class="sub-body">{e(sub["body"])}</p>
<label class="sr" for="sub-email">Email address</label>
<div class="sub-row"><input id="sub-email" name="email" type="email" autocomplete="email" required placeholder="Email address"><button class="btn" type="submit">{e(sub["cta"])}</button></div>
<label class="consent"><input type="checkbox" name="consent" required> Yes, email me Intentional Progress. I can unsubscribe at any time. <a href="/privacy">Privacy</a></label>
<p class="sub-support">{e(sub["support"])}</p>
<p class="sub-msg" role="status" aria-live="polite"></p>
</form>'''
    return f'''<section class="follow" id="follow" aria-labelledby="fo-title">
<div class="wrap follow-grid">
<div>
<h2 id="fo-title" class="h2">{e(f["title"])}</h2>
<p class="lede">{e(f["body"])}</p>
<p class="lede ink">{e(f["soft"])}</p>
</div>
<div>
<ul class="socials" role="list">{links}</ul>
{form}
</div>
</div>
</section>'''


def commercial(s):
    co = s['commercial']
    paras = ''.join(f'<p>{e(t)}</p>' for t in co['body'])
    caps = ''.join(f'<li>{e(x)}</li>' for x in co['capabilities'])
    return f'''<section class="commercial" aria-labelledby="co-title">
<div class="wrap">
<p class="eyebrow">{e(co["eyebrow"]).upper()}</p>
<h2 id="co-title" class="h2">{e(co["title"])}</h2>
<div class="co-grid">
<div class="prose light">{paras}</div>
<div>
<ul class="caps" role="list">{caps}</ul>
</div>
</div>
<p class="co-close">{e(co["close"])}</p>
<p class="actions"><a class="btn btn-light" {link_attrs(co["cta"]["url"])}{track('Enquiry Start', placement='commercial')}>{e(co["cta"]["label"])} <span aria-hidden="true">{'↗' if ext(co['cta']['url']) else '›'}</span></a></p>
</div>
</section>'''


def sona_embed(s, placement, title=None, body=None, heading_id='so-title', tag='h2'):
    """Jules's Sonaverse sona as an inline conversation. Shared by the home page and any creator page that opts in."""
    so = s['sona']; em = so.get('embed') or {}
    if not em.get('id'):
        return ''
    return f'''<div class="sona-block" data-sona-placement="{e(placement)}">
<{tag} id="{heading_id}" class="sona-title">{e(title or so["title"])}</{tag}>
<p class="sona-body">{e(body or so["body"])}</p>
<div class="sona-frame">
<div class="sona-wait" aria-hidden="true"><span class="sona-dot"></span><span class="sona-wait-text">Waking up my sona…</span></div>
<p class="sona-fail" hidden>My sona couldn't load here. <a href="{e(s["contact"]["url"])}" rel="noopener">{e(s["contact"]["label"])} instead <span aria-hidden="true">↗</span></a></p>
<div data-sonaverse-inline></div>
</div>
<script src="{e(em["script"])}" data-sona="{e(em["id"])}" async></script>
<script>/* after 12s the waiting note becomes a fallback link; a loaded sona covers it */{{const f=document.currentScript.previousElementSibling.previousElementSibling;setTimeout(()=>{{f.querySelector('.sona-wait').hidden=true;f.querySelector('.sona-fail').hidden=false;}},12000);}}</script>
</div>'''


SONA_CSS = '''
.sona-block{max-width:880px;margin:0 auto;text-align:center}
.sona-title{margin:0;font-size:clamp(36px,5vw,56px);line-height:1.05;letter-spacing:-.04em;font-weight:700;color:#1d1d1f;text-wrap:balance}
.sona-body{margin:20px auto 0;max-width:600px;font-size:clamp(18px,1.8vw,21px);line-height:1.45;color:#6e6e73}
.sona-frame{margin-top:40px;text-align:left;min-height:330px;position:relative;border-radius:24px;background:#f5f5f7}
.sona-frame:has(iframe){background:transparent}
.sona-frame [data-sonaverse-inline]{position:relative;z-index:1}
.sona-wait,.sona-fail{position:absolute;inset:0;margin:0;display:flex;align-items:center;justify-content:center;gap:12px;padding:24px;text-align:center;font-size:17px;color:#6e6e73}
.sona-wait[hidden],.sona-fail[hidden]{display:none}
.sona-dot{width:10px;height:10px;border-radius:50%;background:#e8590c;animation:sona-pulse 1.4s ease-in-out infinite}
@keyframes sona-pulse{0%,100%{opacity:.35;transform:scale(.8)}50%{opacity:1;transform:scale(1)}}
'''


def sona(c, s):
    if not c.get('sona'):
        return ''
    block = sona_embed(s, c['slug'])
    return f'<section class="sona" aria-labelledby="so-title"><div class="wrap">{block}</div></section>' if block else ''


def footer(c, s):
    product = (f'<li><a {link_attrs(c["product_url"])}{track("Project Click", project=c["product"], placement="footer")}>{e(c["product_name"])}</a></li>'
               if c.get('product_url') else '')
    soc = ''.join(f'<li><a {link_attrs(x["url"])}{track("Social Click", network=x["id"], placement="footer")}>{e(x["label"])}</a></li>' for x in socials(s))
    return f'''<footer class="foot">
<div class="wrap foot-grid">
<div>
<img src="/brand/wordmark-jules-ink.svg" alt="Jules Saunders" width="200" height="30" class="foot-mark">
<p class="foot-tag">{e(s["identity"]["tagline"])}</p>
</div>
<nav aria-label="Footer" class="foot-cols">
<ul role="list">
<li><a href="/"{track('Home Click', placement='footer')}>Personal website</a></li>
<li><a {link_attrs(s["footer"]["contact_url"])}{track('Enquiry Start', placement='footer')}>Contact</a></li>
{product}
<li><a href="/privacy">Privacy policy</a></li>
</ul>
<ul role="list">{soc}</ul>
</nav>
</div>
<div class="wrap foot-small"><p>© Jules Saunders. Analytics only with your consent. <a href="/privacy">Privacy</a> · <a href="/privacy#cookies">Cookie settings</a></p></div>
</footer>'''


# ---------------------------------------------------------------- page

CSS = '''
*,*::before,*::after{box-sizing:border-box}
html{scroll-padding-top:80px;-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:#1d1d1f;font-family:Geist,system-ui,-apple-system,sans-serif;font-size:17px;line-height:1.5;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
img,video{display:block;max-width:100%;height:auto}
a{color:#0066cc;text-decoration:none}
a:hover{text-decoration:underline}
:focus-visible{outline:3px solid #0071e3;outline-offset:3px;border-radius:4px}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.wrap{max-width:1120px;margin:0 auto;padding:0 24px}
.top{position:sticky;top:0;z-index:50;background:rgba(255,255,255,.8);backdrop-filter:saturate(180%) blur(20px);-webkit-backdrop-filter:saturate(180%) blur(20px);border-bottom:1px solid rgba(0,0,0,.08)}
.top-in{min-height:60px;display:flex;align-items:center;justify-content:space-between;gap:16px}
.brand img{height:28px;width:auto}
.top-link{font-size:14px;font-weight:500;color:#424245}
.eyebrow{margin:0 0 28px;font-family:'Geist Mono',ui-monospace,monospace;font-size:13px;letter-spacing:.16em;color:#6e6e73}
.label{margin:0 0 20px;font-size:17px;font-weight:600;color:#e8590c}
.display{margin:0;font-size:clamp(48px,8.4vw,112px);line-height:.98;letter-spacing:-.05em;font-weight:700;text-wrap:balance}
.sunrise{background:linear-gradient(92deg,#f59f00 0%,#e8590c 45%,#d6336c 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.h2{margin:0;max-width:900px;font-size:clamp(38px,5.6vw,72px);line-height:1.04;letter-spacing:-.04em;font-weight:700;text-wrap:balance}
.soft{color:#86868b}
.lede{margin:28px 0 0;max-width:720px;font-size:clamp(19px,2vw,24px);line-height:1.4;letter-spacing:-.01em;color:#6e6e73}
.lede.ink{color:#1d1d1f;font-weight:500}
.narrow{max-width:640px}
.actions{margin:44px 0 0;display:flex;flex-wrap:wrap;align-items:center;gap:16px 28px}
.btn{display:inline-flex;align-items:center;gap:6px;min-height:48px;padding:0 26px;border-radius:999px;background:#0071e3;color:#fff;font-size:17px;font-weight:500;border:0;font-family:inherit;cursor:pointer;transition:background .2s ease}
.btn:hover{background:#0077ed;text-decoration:none}
.btn-light{background:#fff;color:#1d1d1f}
.btn-light:hover{background:#f5f5f7}
.more{font-size:17px;font-weight:500}
.prose p{margin:0 0 20px;font-size:19px;line-height:1.6;color:#424245;max-width:640px}
.prose p:last-child{margin-bottom:0}

/* 1 intro */
.intro{padding:96px 0 112px}
.intro-grid{display:grid;gap:56px;align-items:center}
.intro.has-portrait .intro-grid{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)}
.kicker{margin:20px 0 0;max-width:720px;font-size:clamp(19px,2vw,24px);line-height:1.4;font-weight:600;letter-spacing:-.01em}
.portrait{margin:0}
.portrait-img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:32px;background:#f5f5f7}

/* 2 story */
.story{padding:120px 0;border-top:1px solid #d2d2d7}
.story-grid{margin-top:48px}
.shot{margin:64px 0 0;border-radius:28px;overflow:hidden;background:#f5f5f7;box-shadow:0 30px 80px rgba(0,0,0,.12)}
.shot video,.shot img{width:100%}

/* 3 philosophy */
.philosophy{background:#f5f5f7;padding:140px 0}
.statement{margin:40px 0 0;max-width:940px;font-size:clamp(24px,3vw,38px);line-height:1.22;letter-spacing:-.025em;font-weight:600}
.two-col{margin-top:48px;display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:24px 64px;max-width:940px}
.two-col p{margin:0;font-size:19px;line-height:1.55;color:#424245}
.close{margin:56px 0 0;font-size:clamp(24px,2.6vw,32px);letter-spacing:-.02em;font-weight:700}
.philosophy .actions{margin-top:24px}

/* 4 projects */
.projects{padding:140px 0 120px}
.feature{margin-top:72px;display:grid;gap:40px 64px;align-items:center;padding:64px;border-radius:32px;background:#000;color:#f5f5f7}
.feature.has-shot{grid-template-columns:minmax(0,1fr) minmax(0,1.3fr)}
.tag{margin:0 0 24px;display:flex;align-items:center;gap:12px;font-family:'Geist Mono',ui-monospace,monospace;font-size:12px;letter-spacing:.08em;color:#a1a1a6}
.mark{flex:none;display:inline-block}
.feature-name{margin:0;font-size:clamp(48px,6vw,80px);line-height:1;letter-spacing:-.05em;font-weight:700;color:#fff}
.feature-desc{margin:24px 0 32px;max-width:560px;font-size:clamp(22px,2.4vw,30px);line-height:1.25;letter-spacing:-.02em;font-weight:600;color:var(--accent)}
.feature .more{color:#2997ff}
.feature-shot{margin:0;border-radius:20px;overflow:hidden}
.plist{list-style:none;margin:64px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:56px 48px}
.pitem{padding-top:28px;border-top:1px solid #d2d2d7;display:flex;flex-direction:column;align-items:flex-start;gap:14px}
.pshot{margin:0 0 12px;width:100%;border-radius:20px;overflow:hidden;background:#f5f5f7}
.pname{margin:0;display:flex;align-items:center;gap:12px;font-size:32px;line-height:1.1;letter-spacing:-.035em;font-weight:700}
.pdesc{margin:0;font-size:17px;line-height:1.55;color:#424245;flex:1}
.status{font-family:'Geist Mono',ui-monospace,monospace;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#1a7531;padding:6px 12px;border-radius:999px;background:#eef7f0}

/* 5 follow */
.follow{padding:120px 0;border-top:1px solid #d2d2d7}
.follow-grid{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:56px 80px;align-items:start}
.socials{list-style:none;margin:8px 0 0;padding:0;border-top:1px solid #d2d2d7}
.social{display:flex;align-items:center;gap:16px;min-height:72px;padding:12px 4px;border-bottom:1px solid #d2d2d7;color:#1d1d1f;transition:color .2s ease}
.social:hover{text-decoration:none;color:#0066cc}
.social-label{font-size:21px;font-weight:600;letter-spacing:-.015em}
.social-handle{font-size:15px;color:#6e6e73}
.social-arrow{margin-left:auto;color:#86868b}
.subscribe{margin-top:40px;padding:32px;border-radius:28px;background:#f5f5f7}
.sub-name{margin:0;font-size:24px;letter-spacing:-.02em}
.sub-body,.sub-support{margin:8px 0 0;color:#424245}
.sub-row{margin-top:20px;display:flex;flex-wrap:wrap;gap:10px}
.sub-row input{flex:1 1 220px;min-height:48px;padding:0 20px;border-radius:999px;border:1px solid #d2d2d7;font:inherit;background:#fff}
.consent{margin-top:14px;display:flex;gap:10px;align-items:flex-start;font-size:14px;color:#424245}

/* 6 commercial */
.commercial{background:#000;color:#f5f5f7;padding:140px 0}
.commercial .h2{color:#fff}
.commercial .eyebrow{color:#a1a1a6}
.co-grid{margin-top:48px;display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:40px 80px;align-items:start}
.prose.light p{color:#d2d2d7}
.caps{list-style:none;margin:0;padding:0;border-top:1px solid #333336}
.caps li{padding:14px 0;border-bottom:1px solid #333336;font-size:19px;font-weight:500;color:#f5f5f7}
.co-close{margin:64px 0 0;font-size:clamp(26px,3vw,40px);line-height:1.15;letter-spacing:-.03em;font-weight:700;color:#a1a1a6}

/* 7 sona */
.sona{padding:120px 0;border-top:1px solid #d2d2d7}

/* 8 footer */
.foot{padding:72px 0 32px;background:#f5f5f7;color:#424245;font-size:15px}
.foot-grid{display:flex;flex-wrap:wrap;justify-content:space-between;gap:40px}
.foot-mark{height:30px;width:auto}
.foot-tag{margin:16px 0 0;font-size:19px;font-weight:600;color:#1d1d1f;letter-spacing:-.01em}
.foot-cols{display:flex;flex-wrap:wrap;gap:24px 72px}
.foot-cols ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}
.foot-cols a{color:#424245}
.foot-cols a:hover{color:#1d1d1f}
.foot-small{margin-top:56px;font-size:13px;color:#6e6e73}
.pp-h{margin:48px 0 16px;font-size:24px;letter-spacing:-.02em}
.pp-optout{margin:28px 0;padding:24px 28px;border-radius:24px;background:#f5f5f7}
.btn-ghost{background:#fff;color:#1d1d1f;border:1px solid #d2d2d7}
.btn-ghost:hover{background:#f5f5f7}
.pp-optout p{margin:0 0 14px !important;font-weight:600;color:#1d1d1f !important}
.foot-small a{color:#6e6e73}
.foot-small p{margin:0;padding-top:20px;border-top:1px solid #d2d2d7}

@media (max-width:860px){
 .intro.has-portrait .intro-grid,.feature.has-shot,.follow-grid,.co-grid{grid-template-columns:1fr}
 .intro.has-portrait .portrait{max-width:480px}
}
@media (max-width:600px){
 .wrap{padding:0 20px}
 .foot-cols ul{gap:0}
 .foot-cols a,.foot-small a{display:inline-block;padding:11px 0;min-width:44px}
 .more,.top-link,.prose a{display:inline-block;padding-block:10px;margin-block:-10px}
 .foot-cols a,.foot-small a{padding:12px 0}
 .intro{padding:56px 0 80px}
 .story,.follow{padding:88px 0}
 .philosophy,.commercial{padding:96px 0}
 .projects{padding:96px 0 88px}
 .feature{margin-top:48px;padding:36px 24px;border-radius:28px}
 .actions{gap:14px 24px}
 .btn{width:100%;justify-content:center}
 .actions .more{width:100%;text-align:center}
 .shot{margin-top:48px;border-radius:20px}
}
@media (prefers-reduced-motion:reduce){*{transition:none !important;animation:none !important}}
'''

# One delegated listener sends custom events to Vercel Web Analytics (cookieless).
# Every event also carries the visit's utm_source / utm_content so placements inside
# the product can be compared; Vercel records page views and UTM fields itself.
BANNER = '''<div id="cookie-banner" class="cookie" role="region" aria-label="Cookies" hidden>
<p>I'd like to use analytics cookies to see which ideas people find useful. <a href="/privacy">More</a></p>
<div class="cookie-actions"><button type="button" data-consent="declined">Decline</button><button type="button" data-consent="accepted">Accept</button></div>
</div>
<style>
.cookie{position:fixed;z-index:100;left:16px;bottom:16px;max-width:380px;padding:18px 20px;border-radius:22px;background:rgba(29,29,31,.92);color:#f5f5f7;
backdrop-filter:saturate(180%) blur(20px);-webkit-backdrop-filter:saturate(180%) blur(20px);box-shadow:0 12px 40px rgba(0,0,0,.25);font:14px/1.45 Geist,system-ui,sans-serif}
.cookie[hidden]{display:none}
.cookie p{margin:0}
.cookie a{color:#f5f5f7;text-decoration:underline;text-underline-offset:2px}
.cookie-actions{margin-top:14px;display:flex;gap:8px}
.cookie button{flex:1;min-height:38px;padding:0 16px;border-radius:999px;border:1px solid rgba(255,255,255,.3);background:transparent;color:#f5f5f7;font:inherit;font-weight:500;cursor:pointer}
.cookie button[data-consent="accepted"]{background:#f5f5f7;color:#1d1d1f;border-color:#f5f5f7}
.cookie button:hover{border-color:#f5f5f7}
@media (max-width:600px){.cookie{left:12px;right:12px;bottom:12px;max-width:none}}
</style>'''

SCRIPT = BANNER + '''<script>
window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};
(function(){
var q=new URLSearchParams(location.search),k='cp-utm',u={};
['utm_source','utm_medium','utm_campaign','utm_content'].forEach(function(n){if(q.get(n))u[n]=q.get(n)});
try{if(Object.keys(u).length)sessionStorage.setItem(k,JSON.stringify(u));else u=JSON.parse(sessionStorage.getItem(k)||'{}')}catch(_){}
var page=document.documentElement.dataset.page;
function send(name,data){var d={page:page};for(var n in u)d[n]=u[n];for(var m in data)d[m]=data[m];window.va('event',{name:name,data:d});var g={event:name.toLowerCase().replace(/ /g,'_')};for(var x in d)g[x]=d[x];(window.dataLayer=window.dataLayer||[]).push(g)}
document.addEventListener('click',function(ev){var a=ev.target.closest('[data-track]');if(!a)return;
var d={};try{d=JSON.parse(a.dataset.trackData||'{}')}catch(_){}send(a.dataset.track,d)});
document.querySelectorAll('[data-sona-placement]').forEach(function(el){var pl=el.dataset.sonaPlacement,seen=0,started=0;
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){if(!seen&&es[0].isIntersecting){seen=1;send('Sona View',{placement:pl});io.disconnect()}},{threshold:.4});io.observe(el)}
function start(){if(!started){started=1;send('Sona Start',{placement:pl})}}
el.addEventListener('pointerdown',start);el.addEventListener('keydown',start);
window.addEventListener('blur',function(){setTimeout(function(){var a=document.activeElement;if(a&&a.tagName==='IFRAME'&&el.contains(a))start()},0)})});
function getC(){try{return localStorage.getItem('cookie-consent')}catch(_){return null}}
function setC(v){try{localStorage.setItem('cookie-consent',v)}catch(_){}
if(v==='accepted'){window.loadGTM()}else{gtag('consent','update',{analytics_storage:'denied'});
document.cookie.split(';').forEach(function(k){var n=k.split('=')[0].trim();if(/^_ga/.test(n)){document.cookie=n+'=; Max-Age=0; path=/; domain=.'+location.hostname.replace(/^www\\./,'');document.cookie=n+'=; Max-Age=0; path=/'}})}
var b=document.getElementById('cookie-banner');if(b)b.hidden=true;showState()}
function showState(){var st=document.querySelector('[data-consent-state]');if(!st)return;var v=getC();
st.textContent=v==='accepted'?'You have accepted analytics cookies in this browser.':v==='declined'?'You have declined analytics cookies in this browser.':'You have not chosen yet, so no analytics cookies are set.'}
document.querySelectorAll('[data-consent]').forEach(function(x){x.addEventListener('click',function(){setC(x.dataset.consent)})});
if(!getC()){var bn=document.getElementById('cookie-banner');if(bn)bn.hidden=false}
showState();
var f=document.querySelector('[data-subscribe]');
if(f)f.addEventListener('submit',function(ev){ev.preventDefault();var msg=f.querySelector('.sub-msg');
fetch(f.action,{method:'POST',headers:{'Accept':'application/json'},body:new FormData(f)}).then(function(r){
if(!r.ok)throw 0;send('Email Subscribe',{placement:'follow'});f.reset();msg.textContent='Thank you. Please check your inbox to confirm.'})
.catch(function(){msg.textContent='Something went wrong. Please try again.'})});
})();
</script>
<script defer src="/_vercel/insights/script.js"></script>'''


# Google Analytics through Google Tag Manager (GTM-PMFV3HT3).
# Nothing from Google Tag Manager or Google Analytics loads until the visitor accepts cookies
# in the banner (stored in localStorage as "cookie-consent": "accepted" or "declined").
# Consent mode defaults are all denied, and advertising storage is never granted.
GTM_ID = 'GTM-PMFV3HT3'
GTM_HEAD = """<script>
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'});
gtag('set','ads_data_redaction',true);
window.loadGTM=function(){if(window.gtmLoaded)return;window.gtmLoaded=1;gtag('consent','update',{analytics_storage:'granted'});
dataLayer.push({'gtm.start':new Date().getTime(),event:'gtm.js'});var j=document.createElement('script');j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id=%s';document.head.appendChild(j);};
try{if(localStorage.getItem('cookie-consent')==='accepted')loadGTM()}catch(_){}
</script>""" % GTM_ID


def structured(c, s):
    site = s['site']; url = f'{site}/{c["slug"]}'; idn = s['identity']
    person = {
        '@type': 'Person', '@id': f'{site}/#person', 'name': idn['name'], 'alternateName': idn['alternate_name'],
        'url': site + '/', 'jobTitle': idn['job_title'], 'description': idn['description'],
        'sameAs': [x['url'] for x in socials(s)],
    }
    images = [site + x for x in [idn.get('avatar'), (c['intro'].get('portrait') or {}).get('src')] if x]
    if images:
        person['image'] = images if len(images) > 1 else images[0]
    data = {
        '@context': 'https://schema.org', '@type': 'ProfilePage', '@id': url, 'url': url,
        'name': c['seo']['title'], 'description': c['seo']['description'], 'inLanguage': 'en-GB',
        'mainEntity': person,
        'about': {'@type': 'CreativeWork', 'name': c['product_name'], 'url': c['product_url'], 'creator': {'@id': f'{site}/#person'}},
    }
    return json.dumps(data, ensure_ascii=False, indent=1).replace('</', '<\\/')


def head(title, desc, url, og_title, og_desc, og_image, ld=''):
    og = ''
    if og_image:
        og = f'''<meta property="og:image" content="{e(og_image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(og_title)}">
<meta name="twitter:image" content="{e(og_image)}">'''
    return f'''<head>
<meta charset="utf-8">
{GTM_HEAD}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Jules Saunders">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{e(og_title)}">
<meta property="og:description" content="{e(og_desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="profile:first_name" content="Jules">
<meta property="profile:last_name" content="Saunders">
{og}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@juliansaunders">
<meta name="twitter:creator" content="@juliansaunders">
<meta name="twitter:title" content="{e(og_title)}">
<meta name="twitter:description" content="{e(og_desc)}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/brand/wordmark-J-ink.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@100..900&amp;family=Geist+Mono:wght@400;500&amp;display=swap">
<style>{CSS}{SONA_CSS}</style>
{f'<script type="application/ld+json">{ld}</script>' if ld else ''}
</head>'''


def build(slug):
    s = load('shared'); c = load(slug)
    url = f'{s["site"]}/{c["slug"]}'
    og_path = f'/creators/{c["slug"]}/og.png'
    og_image = s['site'] + og_path if os.path.exists(OUT + og_path) else ''
    body = '\n'.join(x for x in [
        header(c), '<main>', intro(c, s), story(c), philosophy(s), projects(c, s), follow(s), commercial(s), sona(c, s), '</main>', footer(c, s),
    ] if x)
    doc = f'''<!doctype html>
<html lang="en-GB" data-page="{e(c["slug"])}">
{head(c["seo"]["title"], c["seo"]["description"], url, c["seo"]["og_title"], c["seo"]["og_description"], og_image, structured(c, s))}
<body>
<a class="sr" href="#intro-title">Skip to content</a>
{body}
{SCRIPT}
</body>
</html>
'''
    path = os.path.join(OUT, c['slug'] + '.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(doc)
    print(path, len(doc), 'bytes', '' if og_image else '(no og.png yet: run og.py)')


def privacy():
    s = load('shared')
    c = {'slug': 'privacy'}
    url = s['site'] + '/privacy'
    body = '''<main class="wrap" style="padding-top:96px;padding-bottom:120px">
<p class="eyebrow">PRIVACY</p>
<h1 id="intro-title" class="h2">Privacy policy.</h1>
<div class="prose" style="margin-top:48px">
<p>This site does not use advertising trackers or marketing pixels, and it does not ask you to register for anything. It sets analytics cookies only if you accept them.</p>
<h2 class="pp-h">Analytics</h2>
<p>If you accept analytics cookies in the banner, the site uses Google Analytics, loaded through Google Tag Manager, for statistics only. It records the pages you visit, the site that sent you, any campaign tags in the link (such as utm_source), which links and sections you use, how long you stay, and your approximate location, device, browser and operating system. Google Analytics stores this using first-party cookies (named _ga and _ga_…) that let it recognise a returning browser for up to two years. Google processes the data on my behalf. Advertising features and advertising cookies are switched off, and the data is not used for advertising or profiling.</p>
<p>Until you accept, nothing from Google Analytics or Google Tag Manager loads, and no analytics cookies are set. If you decline, that stays the case.</p>
<p>The site also uses Vercel Web Analytics, which counts visits and link clicks without cookies and without identifying you.</p>
<p>Your choice is remembered in your browser's local storage, so the banner doesn't keep asking.</p>
<div class="pp-optout" id="cookies"><p data-consent-state>You have not chosen yet, so no analytics cookies are set.</p><div style="display:flex;flex-wrap:wrap;gap:10px"><button class="btn" type="button" data-consent="accepted">Accept analytics cookies</button><button class="btn btn-ghost" type="button" data-consent="declined">Decline</button></div></div>
<p>Declining removes any Google Analytics cookies already set. You can also block cookies in your browser settings.</p>
<h2 class="pp-h">Other services</h2>
<p>Fonts are served by Google Fonts, which receives your IP address when your browser requests them.</p>
<p>The home page includes a conversation with my sona, provided by Sonaverse. When it loads, your browser contacts sonaverse.ai, and anything you type or say to the sona is handled by Sonaverse under its own policy.</p>
<p>Links to other sites, including Kybernaut, Sonaverse, Daring Exploit and social networks, are governed by those sites' own policies.</p>
<p>If you have a question about this site and your data, please get in touch through <a href="https://daringexploit.com/#contact" rel="noopener">Daring Exploit</a>.</p>
</div>
</main>'''
    foot = footer(c, s)
    doc = f'''<!doctype html>
<html lang="en-GB" data-page="privacy">
{head("Privacy policy · Jules Saunders", "How this site uses analytics and handles personal data, and how to turn analytics off.", url, "Privacy policy", "How this site uses analytics, and how to turn it off.", "")}
<body>
{header(c)}
{body}
{foot}
{SCRIPT}
</body>
</html>
'''
    with open(os.path.join(OUT, 'privacy.html'), 'w', encoding='utf-8') as f:
        f.write(doc)
    print(os.path.join(OUT, 'privacy.html'), len(doc), 'bytes')


if __name__ == '__main__':
    slugs = sys.argv[1:] or sorted(n[:-5] for n in os.listdir(CFG) if n.endswith('.json') and n != 'shared.json')
    for sl in slugs:
        build(sl)
    if not sys.argv[1:]:
        privacy()
