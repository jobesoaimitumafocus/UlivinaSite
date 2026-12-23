"""Costruisce il sito completo in ../docs. Uso: python3 genera.py   (serve Pillow: pip3 install pillow)"""
import html, json, shutil, pathlib, urllib.parse
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from impostazioni import *
from testi import T
from legale import L

Q = pathlib.Path(__file__).resolve().parent
OUT = Q.parent / "docs"
LANGS = ["it", "es", "en"]
SHOTS = ["today", "birthday", "cook", "agenda", "health", "shopping", "plants", "tree", "home"]
SW, SH = 1206, 2622              # schermate iPhone 17 Pro
CSS_V = "5"                      # cambiare quando cambia site.css o site.js (svuota la cache dei browser)
TIT = TITOLARE or "Ulivina"

def put(rel, txt):
    p = OUT / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding="utf-8")

# ---------- immagini ----------
def webp(im, path, w, q=80):
    h = round(im.height * w / im.width)
    im.resize((w, h), Image.LANCZOS).save(OUT / path, "WEBP", quality=q, method=6)

def images():
    img = OUT / "assets/img"; img.mkdir(parents=True, exist_ok=True)
    for l in LANGS:
        for s in SHOTS:
            im = Image.open(Q / f"schermate/{l}/{s}.png").convert("RGB")
            for w in (390, 780): webp(im, f"assets/img/{s}-{l}-{w}.webp", w, 82)
    jose = Image.open(Q / "foto/jose.jpg").convert("RGB")
    for w in (400, 640): webp(jose, f"assets/img/jose-{w}.webp", w, 82)
    icon = Image.open(Q / "foto/icona.png").convert("RGB")
    ic = OUT / "assets/icons"; ic.mkdir(parents=True, exist_ok=True)
    for w in (64, 128): webp(icon, f"assets/icons/icon-{w}.webp", w, 90)
    icon.resize((180, 180), Image.LANCZOS).save(ic / "apple-touch-icon.png")
    for w in (192, 512): icon.resize((w, w), Image.LANCZOS).save(ic / f"icon-{w}.png")
    # favicon con angoli arrotondati
    f = icon.resize((256, 256), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", f.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 255, 255), 58, fill=255); f.putalpha(m)
    f.save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    f.resize((32, 32), Image.LANCZOS).save(ic / "favicon-32.png")
    for l in LANGS: og(l, icon)

def og(l, icon):
    """Anteprima per WhatsApp, Facebook, X, LinkedIn: 1200×630."""
    W, H = 1200, 630
    bg = Image.new("RGB", (W, H), (251, 250, 247))
    d = ImageDraw.Draw(bg)
    d.ellipse((760, -120, 1380, 520), fill=(233, 239, 230))
    serif = "/System/Library/Fonts/Supplemental/Georgia.ttf"
    sans = "/System/Library/Fonts/Supplemental/Arial.ttf"
    ic = icon.resize((84, 84), Image.LANCZOS)
    m = Image.new("L", (84, 84), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 83, 83), 19, fill=255)
    bg.paste(ic, (72, 70), m)
    d.text((176, 84), "Ulivina", font=ImageFont.truetype(serif, 50), fill=(28, 30, 27))
    a, b = T[l]["og"].split(". ", 1)
    y = 225
    for line, col in ((a + ".", (28, 30, 27)), (b, (79, 107, 85))):
        fs = 64
        while ImageFont.truetype(serif, fs).getlength(line) > 640: fs -= 2
        d.text((72, y), line, font=ImageFont.truetype(serif, fs), fill=col); y += fs + 18
    d.text((72, 520), T[l]["soon"], font=ImageFont.truetype(sans, 26), fill=(94, 99, 92))
    # telefono
    shot = Image.open(Q / f"schermate/{l}/today.png").convert("RGB")
    pw = 300; ph = round(pw * SH / SW)
    shot = shot.resize((pw, ph), Image.LANCZOS)
    px, py = 820, 64
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((px - 4, py + 18, px + pw + 24, py + ph + 40), 54, fill=90)
    bg.paste((60, 70, 60), (0, 0), sh.filter(ImageFilter.GaussianBlur(26)))
    frame = Image.new("L", (pw + 24, ph + 24), 0); ImageDraw.Draw(frame).rounded_rectangle((0, 0, pw + 23, ph + 23), 52, fill=255)
    bg.paste((28, 30, 27), (px - 12, py - 12), frame)
    mm = Image.new("L", (pw, ph), 0); ImageDraw.Draw(mm).rounded_rectangle((0, 0, pw - 1, ph - 1), 42, fill=255)
    bg.paste(shot, (px, py), mm)
    bg.save(OUT / f"assets/img/og-{l}.jpg", quality=86)

# ---------- pezzi ----------
def esc(s): return html.escape(s, quote=True)
def strip(s): return s.replace("<br>", " ").replace("<em>", "").replace("</em>", "").replace("&nbsp;", " ")

def mail(l):
    t = T[l]
    q = urllib.parse.urlencode({"subject": t["mail_subj"], "body": t["mail_body"]}, quote_via=urllib.parse.quote)
    return f"mailto:{EMAIL}?{q}"

def cta_href(l): return f"https://apps.apple.com/app/id{APP_ID}" if APP_ID else mail(l)
def cta_text(l): return T[l]["cta_live"] if APP_ID else T[l]["cta"]

def head(l, title, desc, path, alts, robots="index,follow", canon=None):
    t = T[l]
    links = "".join(f'<link rel="alternate" hreflang="{k}" href="{SITO}{v}">\n' for k, v in alts.items())
    if alts: links += f'<link rel="alternate" hreflang="x-default" href="{SITO}{alts["it"]}">\n'
    can = f'<link rel="canonical" href="{SITO}{canon or path}">\n' if path else ""
    banner = f'<meta name="apple-itunes-app" content="app-id={APP_ID}">\n' if APP_ID else ""
    ld = ""
    if path == t["path"]["home"]:
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Ulivina",
            "operatingSystem": "iOS 26, Android 10", "applicationCategory": "LifestyleApplication",
            "description": strip(t["desc"]), "url": SITO + path, "inLanguage": l,
            "author": {"@type": "Person", "name": "Jose"}}, ensure_ascii=False) + "</script>\n"
    return f'''<!DOCTYPE html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'sha256-{LD_HASH}'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; object-src 'none'; frame-src 'none'; base-uri 'self'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
{can}{links}<meta name="theme-color" content="#FBFAF7">
<meta name="color-scheme" content="light">
<meta name="format-detection" content="telephone=no">
{banner}<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icons/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ulivina">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITO}{path or '/'}">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:image" content="{SITO}/assets/img/og-{l}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(t['og'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/newsreader.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={CSS_V}">
<script src="/assets/js/site.js?v={CSS_V}" defer></script>
{ld}</head>
'''

LD_HASH = ""   # calcolato in main() per lo script ld+json di ogni lingua (vedi csp_hashes)

def brand(l): return f'<a class="brand" href="{T[l]["path"]["home"]}"><img src="/assets/icons/icon-64.webp" srcset="/assets/icons/icon-64.webp 1x, /assets/icons/icon-128.webp 2x" width="32" height="32" alt=""><span>Ulivina</span></a>'

def top(l, alts, cta=True):
    t = T[l]
    ls = "".join(f'<a href="{alts[k]}" lang="{k}" hreflang="{k}" data-lang="{k}" title="{T[k]["nome"]}"{" aria-current=\"page\"" if k == l else ""}>{k.upper()}</a>' for k in LANGS)
    c = f'<a class="btn btn-s" href="{cta_href(l)}">{t["menu_cta"] if not APP_ID else "App Store"}</a>' if cta else ""
    return f'''<body>
<a class="skip" href="#main">{t['skip']}</a>
<header class="top"><div class="wrap">
{brand(l)}
<nav class="langs" aria-label="{t['lang']}">{ls}</nav>
{c}
</div></header>
'''

def foot(l):
    t = T[l]; p = t["path"]; f = t["ft"]
    who = f"<p>{esc(TITOLARE)}</p>" if TITOLARE else ""
    return f'''<footer class="foot"><div class="wrap">
<div class="foot-brand">{brand(l)}<p>{t['ft_tag']}</p></div>
<ul>
<li><a href="{p['sup']}">{f['sup']}</a></li><li><a href="{p['priv']}">{f['priv']}</a></li><li><a href="{p['terms']}">{f['terms']}</a></li><li><a href="mailto:{EMAIL}">{f['contact']}</a></li>
</ul>
<div class="foot-legal">{who}<p>© 2026 Ulivina. {t['made']}</p><p>{t['tm']}</p></div>
</div></footer>
</body>
</html>
'''

def phone(l, s, sizes="(min-width: 960px) 340px, 72vw", lazy=True, cls="phone"):
    t = T[l]
    load = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    return (f'<div class="{cls}"><img src="/assets/img/{s}-{l}-780.webp" srcset="/assets/img/{s}-{l}-390.webp 390w, /assets/img/{s}-{l}-780.webp 780w" '
            f'sizes="{sizes}" width="{SW}" height="{SH}" alt="{esc(t["shot_alt"][s])}" {load}></div>')

ICON = {
  "money": '<path d="M3 7.5h18v10H3z"/><circle cx="12" cy="12.5" r="2.6"/><path d="M6 10.5v4M18 10.5v4"/>',
  "archive": '<path d="M3.5 5h17v4h-17z"/><path d="M5 9v10h14V9"/><path d="M10 13h4"/>',
  "broom": '<path d="M14.5 3.5 10 10"/><path d="M7.2 10.2 12.8 13.8 10.5 20.5c-2.6-.3-5.3-2-6.5-4.2l3.2-6.1z"/><path d="M7.6 16.6 6 19"/>',
  "gift": '<path d="M4 9h16v4H4z"/><path d="M5.5 13v7h13v-7M12 9v11"/><path d="M12 9C10.5 5.5 7 5.6 7.4 7.6 7.7 9 12 9 12 9zM12 9c1.5-3.5 5-3.4 4.6-1.4C16.3 9 12 9 12 9z"/>',
  "watch": '<rect x="6.5" y="6" width="11" height="12" rx="3"/><path d="M9 6l.6-3h4.8l.6 3M9 18l.6 3h4.8l.6-3M12 9.5V12l1.6 1"/>',
  "widget": '<rect x="3.5" y="3.5" width="7.5" height="7.5" rx="2"/><rect x="13" y="3.5" width="7.5" height="7.5" rx="2"/><rect x="3.5" y="13" width="17" height="7.5" rx="2"/>',
  "siri": '<path d="M4 12h1.5M7.5 8.5v7M11 5.5v13M14.5 8v8M18 10.5v3M20.5 12H20"/>',
  "pin": '<path d="M12 21s-6.5-6.1-6.5-11a6.5 6.5 0 0 1 13 0c0 4.9-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
  "user": '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/>',
  "face": '<path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 2h-2M8 20H6a2 2 0 0 1-2-2v-2"/><path d="M9 9.5v1M15 9.5v1M12 9.5v3.5h-1M9.5 15.5c1.4 1.2 3.6 1.2 5 0"/>',
  "copy": '<rect x="8" y="8" width="12" height="12" rx="2.5"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
  "noad": '<circle cx="12" cy="12" r="8.5"/><path d="M6 6l12 12"/>',
  "check": '<path d="M5 12.5l4.2 4.2L19 7"/>',
  "leaf": '<path d="M5 19C5 10 10 5 19 5c0 9-5 14-14 14z"/><path d="M5 19 13 11"/>',
}
def ico(n, cls="ic"): return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICON[n]}</svg>'

# Ramo d'ulivo decorativo (stesso segno dell'icona dell'app)
BRANCH = '''<svg class="branch" viewBox="0 0 400 400" aria-hidden="true" focusable="false"><path d="M70 360C130 270 220 170 340 60" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round"/>
<g fill="currentColor"><path d="M118 292c-22-26-26-60-14-86 22 26 26 60 14 86z"/><path d="M130 286c30-14 64-10 86 8-30 14-64 10-86-8z"/><path d="M176 226c-20-28-22-62-8-86 20 28 22 62 8 86z"/><path d="M188 220c30-12 64-6 84 14-30 12-64 6-84-14z"/><path d="M236 160c-16-30-14-64 2-86 16 30 14 64-2 86z"/><path d="M250 156c30-10 62-2 80 20-30 10-62 2-80-20z"/><path d="M300 98c-8-28-2-56 14-72 8 28 2 56-14 72z"/></g></svg>'''

def qa(items, open_first=False):
    return "".join(f'<details{" open" if open_first and i == 0 else ""}><summary>{q}<span class="pm" aria-hidden="true"></span></summary><div class="ans"><p>{a}</p></div></details>\n' for i, (q, a) in enumerate(items))

def video(l):
    """Video demo (solo se esiste per questa lingua: assets/video/ulivina-<l>.mp4)."""
    t = T[l]; v = t.get("vid_src", l)
    if not (Q / f"fissi/assets/video/ulivina-{v}.mp4").exists(): return ""
    return f'''<section class="video" id="video"><div class="wrap narrow center">
<div class="reveal"><p class="kicker">{t['vid_k']}</p><h2>{t['vid_h']}</h2><p class="body">{t['vid_p']}</p></div>
<div class="video-frame reveal"><video controls playsinline preload="none" poster="/assets/video/ulivina-{v}.jpg" width="1080" height="1920" aria-label="{esc(t['vid_alt'])}">
<source src="/assets/video/ulivina-{v}.mp4" type="video/mp4"></video></div>
</div></section>
'''

# ---------- pagine ----------
def alts(key): return {l: T[l]["path"][key] for l in LANGS}

def home(l, root=False):
    t = T[l]; p = t["path"]
    notes = "".join(f'<div class="note n{i}"><img src="/assets/icons/icon-64.webp" width="28" height="28" alt=""><div><p class="nk">ULIVINA · {esc(k)}</p><p class="nt">{esc(a)}</p><p class="ns">{esc(b)}</p></div></div>' for i, (k, a, b) in enumerate(t["notes"]))
    trust = "".join(f'<li>{ico("check")}{x}</li>' for x in t["trust"])
    chips = "".join(f'<li style="--i:{i}">{esc(c)}</li>' for i, c in enumerate(t["chips"]))
    demo = json.dumps([{"q": a, "k": b, "v": c} for a, b, c in t["demo"]], ensure_ascii=False)
    d0 = t["demo"][0]
    feats = ""
    for i, f in enumerate(t["feats"]):
        bl = "".join(f'<li>{ico("check")}<span>{x}</span></li>' for x in f["b"])
        feats += f'''<section class="feat{' flip' if i % 2 else ''}" id="{f['id']}"><div class="wrap">
<div class="feat-copy reveal"><p class="kicker">{f['k']}</p><h2>{f['h']}</h2><p class="body">{f['p']}</p><ul class="ticks">{bl}</ul></div>
<div class="feat-art reveal">{phone(l, f['shot'])}</div>
</div></section>
'''
    tiles = "".join(f'<li class="tile reveal">{ico(n)}<h3>{h}</h3><p>{d}</p></li>' for n, h, d in t["tiles"])
    rt = "".join(f'<li class="reveal">{ico(n)}<h3>{h}</h3><p>{d}</p></li>' for n, h, d in t["rem_tiles"])
    pp = "".join(f'<li>{ico(n)}<div><h3>{h}</h3><p>{d}</p></div></li>' for n, (h, d) in zip(("user", "face", "copy", "noad"), t["priv_pts"]))
    fp = "".join(f"<p>{x}</p>" for x in t["f_p"])
    return head(l, t["title"], t["desc"], "/" if root else p["home"], alts("home"), canon=p["home"]) + top(l, alts("home")) + f'''<main id="main">
<section class="hero"><div class="wrap">
<div class="hero-copy">
<p class="eyebrow"><span class="dot"></span>{t['eyebrow']}</p>
<h1>{t['h1']}</h1>
<p class="lead">{t['lead']}</p>
<div class="ctas"><a class="btn" href="{cta_href(l)}">{cta_text(l)}</a><a class="btn btn-ghost" href="#how">{t['cta2']}</a></div>
<ul class="trust">{trust}</ul>
</div>
<div class="hero-art">
{BRANCH}
{phone(l, "today", "(min-width: 960px) 360px, 70vw", lazy=False)}
{notes}
</div>
</div></section>

<section class="pain" id="pain"><div class="wrap narrow reveal">
<p class="kicker">{t['pain_k']}</p>
<h2>{t['pain_h']}</h2>
<ul class="chips" aria-hidden="true">{chips}</ul>
<p class="body big">{t['pain_p']}</p>
</div></section>

<section class="how" id="how"><div class="wrap">
<div class="how-copy reveal"><p class="kicker">{t['how_k']}</p><h2>{t['how_h']}</h2><p class="body">{t['how_p']}</p></div>
<div class="demo reveal" data-demo="{esc(demo)}" data-ok="{esc(t['demo_ok'])}">
<div class="demo-card">
<p class="demo-label">{t['demo_label']}</p>
<p class="demo-input"><span class="demo-text">{esc(d0[0])}</span><span class="caret" aria-hidden="true"></span></p>
</div>
<div class="demo-result" aria-live="polite">
<span class="demo-badge">{ico("leaf")}<span class="demo-ok">{t['demo_ok']}</span></span>
<p class="demo-kind">{esc(d0[1])}</p>
<p class="demo-val">{esc(d0[2])}</p>
</div>
</div>
</div></section>

{video(l)}
{feats}
<section class="house" id="house"><div class="wrap">
<div class="center reveal"><p class="kicker">{t['home_k']}</p><h2>{t['home_h']}</h2></div>
<div class="house-grid">
<div class="house-art reveal">{phone(l, "home")}</div>
<ul class="tiles">{tiles}</ul>
</div>
</div></section>

<section class="remind" id="reminders"><div class="wrap">
<div class="remind-copy reveal"><p class="kicker">{t['rem_k']}</p><h2>{t['rem_h']}</h2><p class="body">{t['rem_p']}</p></div>
<div class="remind-notes reveal" aria-hidden="true">{notes}</div>
<ul class="mini">{rt}</ul>
</div></section>

<section class="tree" id="tree"><div class="wrap">
<div class="tree-art reveal">{phone(l, "tree")}</div>
<div class="tree-copy reveal"><p class="kicker">{t['tree_k']}</p><h2>{t['tree_h']}</h2><p class="body">{t['tree_p']}</p></div>
</div></section>

<section class="privacy" id="privacy"><div class="wrap">
<div class="privacy-copy reveal"><p class="kicker">{t['priv_k']}</p><h2>{t['priv_h']}</h2><p class="body">{t['priv_p']}</p><p><a class="link" href="{p['priv']}">{t['priv_a']} →</a></p></div>
<ul class="privacy-pts reveal">{pp}</ul>
</div></section>

<section class="founder" id="founder"><div class="wrap">
<figure class="reveal"><img src="/assets/img/jose-640.webp" srcset="/assets/img/jose-400.webp 400w, /assets/img/jose-640.webp 640w" sizes="(min-width: 960px) 400px, 80vw" width="640" height="823" alt="{esc(t['f_alt'])}" loading="lazy" decoding="async"></figure>
<div class="founder-copy reveal"><p class="kicker">{t['f_k']}</p><h2>{t['f_h']}</h2>{fp}<p class="sign">{t['f_sign']}<span>{t['f_role']}</span></p></div>
</div></section>

<section class="faq" id="faq"><div class="wrap narrow">
<div class="center reveal"><p class="kicker">{t['q_k']}</p><h2>{t['q_h']}</h2></div>
<div class="qa reveal">{qa(t['q'])}</div>
<p class="center"><a class="link" href="{p['sup']}">{t['q_more']} →</a></p>
</div></section>

<section class="end" id="start"><div class="wrap narrow center reveal">
<img class="end-icon" src="/assets/icons/icon-128.webp" width="72" height="72" alt="" loading="lazy">
<h2>{t['end_h']}</h2>
<p class="body">{t['end_p']}</p>
<a class="btn btn-big" href="{cta_href(l)}">{cta_text(l)}</a>
<p class="soon">{t['soon']}</p>
</div></section>
</main>
''' + foot(l)

def support(l):
    t = T[l]
    groups = "".join(f'<section class="sp-group"><h2>{g}</h2><div class="qa">{qa(items)}</div></section>\n' for g, items in t["sp_g"])
    return head(l, f"{t['sp_t']} · Ulivina", t["sp_d"], t["path"]["sup"], alts("sup")) + top(l, alts("sup")) + f'''<main id="main" class="page">
<section class="page-hero"><div class="wrap narrow">
<h1>{t['sp_h']}</h1><p class="lead">{t['sp_p']}</p>
<p><a class="btn" href="mailto:{EMAIL}">{EMAIL}</a></p>
<p class="tip">{t['sp_tip']}</p>
</div></section>
<div class="wrap narrow">{groups}</div>
</main>
''' + foot(l)

def legal(l, kind):
    t = T[l]; g = L[l]
    title = g["priv_t"] if kind == "priv" else g["terms_t"]
    lead = g["priv_lead"] if kind == "priv" else g["terms_lead"]
    secs = g["priv"] if kind == "priv" else g["terms"]
    body = "".join(f'<section><h2>{h}</h2>' + "".join(f"<p>{x}</p>" for x in ps) + "</section>\n" for h, ps in secs)
    body = body.replace("{EMAIL}", EMAIL).replace("{TITOLARE}", esc(TIT))
    date = {"it": "21 dicembre 2026", "es": "21 de diciembre de 2026", "en": "December 21, 2026"}[l]
    return head(l, f"{title} · Ulivina", strip(lead), t["path"][kind], alts(kind)) + top(l, alts(kind)) + f'''<main id="main" class="page legal">
<article class="wrap narrow">
<h1>{title}</h1>
<p class="upd">{g['upd']}: {date}</p>
<p class="lead">{lead}</p>
{body}</article>
</main>
''' + foot(l)

def notfound():
    b = "".join(f'<section class="nf" lang="{l}" data-l="{l}"><h1>{T[l]["nf_h"]}</h1><p class="lead">{T[l]["nf_p"]}</p><p><a class="btn" href="{T[l]["path"]["home"]}">{T[l]["nf_a"]}</a></p></section>\n' for l in LANGS)
    return head("it", "404 · Ulivina", T["it"]["nf_p"], "", {}, robots="noindex") + top("it", alts("home"), cta=False) + f'<main id="main" class="page nf-page"><div class="wrap narrow center">{BRANCH}\n{b}</div></main>\n</body>\n</html>\n'

def sitemap():
    def u(path, a):
        x = "".join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{SITO}{v}"/>' for k, v in a.items())
        x += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITO}{a["it"]}"/>'
        return f"<url><loc>{SITO}{path}</loc><lastmod>{DATA}</lastmod>{x}</url>\n"
    b = "".join(u(T[l]["path"][k], alts(k)) for k in ("home", "sup", "priv", "terms") for l in LANGS)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{b}</urlset>\n'

def manifest():
    return json.dumps({"name": "Ulivina", "short_name": "Ulivina", "start_url": "/", "display": "browser",
                       "background_color": "#FBFAF7", "theme_color": "#FBFAF7",
                       "icons": [{"src": "/assets/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                                 {"src": "/assets/icons/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1)

def csp_fix(txt):
    """La pagina ha un solo script in linea (i dati per Google): la sua impronta entra nella regola di sicurezza."""
    import base64, hashlib, re
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', txt, re.S)
    if not m: return txt.replace(" 'sha256-'", "")
    h = base64.b64encode(hashlib.sha256(m.group(1).encode()).digest()).decode()
    return txt.replace("'sha256-'", f"'sha256-{h}'")

def main():
    # I video demo pesano: in git c'è solo la copia in docs/. Se manca in fissi/ (copia appena scaricata), la si riprende da lì.
    vid = Q / "fissi/assets/video"
    if not vid.exists() and (OUT / "assets/video").exists(): shutil.copytree(OUT / "assets/video", vid)
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(Q / "fissi", OUT)
    images()
    pages = {}
    for l in LANGS:
        p = T[l]["path"]
        pages[p["home"] + "index.html"] = home(l)
        pages[p["sup"] + "index.html"] = support(l)
        pages[p["priv"] + "index.html"] = legal(l, "priv")
        pages[p["terms"] + "index.html"] = legal(l, "terms")
    pages["/index.html"] = home("it", root=True)     # ulivina.com: italiano; site.js porta chi usa ES o EN alla sua lingua
    pages["/404.html"] = notfound()
    for rel, txt in pages.items(): put(rel.lstrip("/"), csp_fix(txt))
    put("sitemap.xml", sitemap())
    put("site.webmanifest", manifest())
    put("CNAME", SITO.split("//")[1] + "\n")
    put("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITO}/sitemap.xml\n")
    put(".well-known/security.txt", f"Contact: mailto:{EMAIL}\nExpires: 2027-12-31T23:00:00.000Z\nPreferred-Languages: it, es, en\nCanonical: {SITO}/.well-known/security.txt\n")
    put(".nojekyll", "")
    print("Sito pronto in", OUT)

main()
