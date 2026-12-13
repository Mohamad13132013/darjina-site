#!/usr/bin/env python3
"""Stamp the shared <head>, header and footer around each page body.

The site itself is plain static HTML; this script only saves copy-pasting the
chrome into 16 files. Python 3.8+, standard library only. Run from anywhere:

    python website/tools/build.py

Inputs : tools/pages/<lang>/<slug>.html   (page body + a small meta block)
         tools/partials/[<lang>/]<name>.html  (reusable snippets, {{> name}})
Outputs: /<slug>/index.html (ar), /en/<slug>/index.html (en), 404.html,
         sitemap.xml, robots.txt, site.webmanifest

Public order page (TICKET-047, ADR-0036 section 9): tools/pages/o.html -> o/index.html, one page
for every shop (Arabic text written here, English switched in place by assets/js/order.js), texts
from assets/js/order-strings.js (tools/gen_order_strings.py), noindex, not in the sitemap,
`Disallow: /o/` in robots.txt; 404.html starts with the script that forwards /o/<handle>[/<code>]
to /o/?h=...&m=... (GitHub Pages has no rewrites).
"""
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
DOMAIN = "https://darjina.com"
# UI text shown inside the phone mockups ({{t:key}})
MOCK = json.loads((TOOLS / "mock_strings.json").read_text(encoding="utf-8"))
PAGES = ["home", "features", "how-it-works", "about", "contact", "privacy", "delete-account", "404"]
NAV = ["home", "features", "how-it-works", "about", "contact"]
# (slug, label key in S); the deletion page (TICKET-064, ADR-0040 section 5) follows the privacy link
FOOTER_LINKS = [(n, "nav." + n) for n in ("home", "features", "how-it-works", "about", "contact", "privacy")]
FOOTER_LINKS.append(("delete-account", "footer.delete_account"))

WA = "https://wa.me/97336369493"
MAIL = "mailto:info@darjina.com"
TEL = "tel:+97336369493"

# Shared strings, copied from content/<lang>/site.md (keys kept in comments)
S = {
    "ar": {
        "dir": "rtl", "locale": "ar_BH", "locale_alt": "en_BH",
        "brand": "دارجينا",
        "nav.home": "الرئيسية", "nav.features": "المزايا", "nav.how-it-works": "كيف يعمل",
        "nav.about": "من نحن", "nav.contact": "تواصل معنا", "nav.privacy": "سياسة الخصوصية",
        "nav.lang_switch": "English", "nav.cta_primary": "اطلب عرضاً تجريبياً",
        "nav.menu_open": "القائمة", "nav.menu_close": "إغلاق القائمة",
        "nav.skip": "انتقل إلى المحتوى", "nav.aria": "القائمة الرئيسية",
        "cta.demo_href": "https://wa.me/97336369493?text=%D8%A3%D8%B1%D9%8A%D8%AF%20%D8%B9%D8%B1%D8%B6%D8%A7%D9%8B%20%D8%AA%D8%AC%D8%B1%D9%8A%D8%A8%D9%8A%D8%A7%D9%8B%20%D9%84%D8%AA%D8%B7%D8%A8%D9%8A%D9%82%20%D8%AF%D8%B1%D8%AC%D9%8A%D9%86%D8%A9",
        "footer.about_text": "تطبيق عربي لمحلات خياطة العبايات في الخليج. يرتّب الفواتير والقياسات والدفعات ومتابعة الطلبات في مكان واحد.",
        "footer.links_title": "روابط", "footer.contact_title": "تواصل",
        "footer.email_label": "البريد:", "footer.phone_label": "هاتف وواتساب:",
        "footer.location": "مملكة البحرين",
        "footer.availability": "متوفر الآن على iPhone من <a href='https://apps.apple.com/bh/app/darjina/id6758571914'>App Store</a>، ونسخة Android قريباً على Google Play.",
        "footer.copyright": "© 2026 دارجينا. جميع الحقوق محفوظة.",
        "footer.made_in": "صُنع في البحرين لمحلات العبايات في الخليج.",
        "footer.aria": "روابط التذييل",
        "footer.delete_account": "حذف الحساب",
        "logo_alt": "دارجينا Darjina",
        "og_alt": "شعار دارجينا: رسم لامرأة بعباءة بألوان الأخضر البحري، وعبارة The app for abaya tailor shops",
        "description": "تطبيق عربي لمحلات العبايات: فاتورة خلال ثوانٍ، قياسات على صورة العباية، دفعات وعربون، متابعة الطلبات ولوحة للمالك. اطلب عرضاً تجريبياً.",
        "placeholder": "",
    },
    "en": {
        "dir": "ltr", "locale": "en_BH", "locale_alt": "ar_BH",
        "brand": "Darjina",
        "nav.home": "Home", "nav.features": "Features", "nav.how-it-works": "How it works",
        "nav.about": "About us", "nav.contact": "Contact us", "nav.privacy": "Privacy policy",
        "nav.lang_switch": "العربية", "nav.cta_primary": "Request a demo",
        "nav.menu_open": "Menu", "nav.menu_close": "Close menu",
        "nav.skip": "Skip to content", "nav.aria": "Main menu",
        "cta.demo_href": "https://wa.me/97336369493?text=I%27d%20like%20a%20demo%20of%20the%20Darjina%20app",
        "footer.about_text": "An Arabic-first app for abaya tailor shops in the GCC. It keeps receipts, measurements, payments and order tracking together in one place.",
        "footer.links_title": "Links", "footer.contact_title": "Contact",
        "footer.email_label": "Email:", "footer.phone_label": "Phone and WhatsApp:",
        "footer.location": "Kingdom of Bahrain",
        "footer.availability": "Available now on iPhone from the <a href='https://apps.apple.com/bh/app/darjina/id6758571914'>App Store</a>; the Android version is coming soon to Google Play.",
        "footer.copyright": "© 2026 Darjina. All rights reserved.",
        "footer.made_in": "Made in Bahrain for abaya shops across the GCC.",
        "footer.aria": "Footer links",
        "footer.delete_account": "Delete your account",
        "logo_alt": "Darjina",
        "og_alt": "Darjina logo: a woman in a flowing sea-green abaya, with the line The app for abaya tailor shops",
        "description": "An Arabic-first app for abaya shops: receipts in seconds, measurements on an abaya picture, deposits and payments, order tracking and an owner dashboard.",
        # Shown on every English page until content/en/<page>.md is applied
        "placeholder": "",
    },
}

FONTS = {
    "ar": "https://fonts.googleapis.com/css2?family=El+Messiri:wght@500;600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap",
    "en": "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap",
}

ICONS = {
    "receipt": '<path d="M5 3h14v18l-3-2-2 2-2-2-2 2-2-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    "ruler": '<rect x="2.5" y="7" width="19" height="10" rx="2"/><path d="M6.5 7v4M10 7v2.5M13.5 7v4M17 7v2.5"/>',
    "share": '<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/>',
    "wallet": '<path d="M19 7V5.5A1.5 1.5 0 0 0 17.5 4H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2H5"/><circle cx="16.5" cy="13.5" r="1.3" fill="currentColor" stroke="none"/>',
    "timeline": '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M3.5 6l1.3 1.3L7 5M3.5 12l1.3 1.3L7 11"/><circle cx="5" cy="18" r="1.4"/>',
    "dashboard": '<rect x="3" y="3" width="7.5" height="9" rx="1.5"/><rect x="13.5" y="3" width="7.5" height="5" rx="1.5"/><rect x="13.5" y="11" width="7.5" height="10" rx="1.5"/><rect x="3" y="15" width="7.5" height="6" rx="1.5"/>',
    "lock": '<rect x="4.5" y="10.5" width="15" height="10.5" rx="2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    "id-card": '<rect x="2.5" y="5" width="19" height="14" rx="2"/><circle cx="8.5" cy="11" r="2.2"/><path d="M5.5 16c.6-1.5 1.8-2.2 3-2.2s2.4.7 3 2.2M14.5 10h4M14.5 13.5h3"/>',
    "language": '<path d="M4 5h8M8 3v2M6 5c0 4 2.5 7 5.5 8.5M10 5c-.5 3.5-3 6.5-6 8"/><path d="M12.5 21l4-10 4 10M14 17.5h5"/>',
    "history": '<path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1L3.5 8.5"/><path d="M3.5 3.5v5h5"/><path d="M12 7.5V12l3 2"/>',
    "chat": '<path d="M20.5 11.5a8.5 8.5 0 0 1-12.6 7.4L3.5 20.5l1.6-4.3A8.5 8.5 0 1 1 20.5 11.5z"/><path d="M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01" stroke-width="2.6"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/>',
    "phone": '<path d="M5 3.5h3.2l1.6 4.3-2.1 1.4a11 11 0 0 0 5.1 5.1l1.4-2.1 4.3 1.6V17a3 3 0 0 1-3 3A15.5 15.5 0 0 1 2 6.5a3 3 0 0 1 3-3z"/>',
    "map-pin": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "arrow": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "store": '<path d="M3.5 9.5L5 4h14l1.5 5.5"/><path d="M3.5 9.5a2.8 2.8 0 0 0 5.6 0 2.9 2.9 0 0 0 5.8 0 2.8 2.8 0 0 0 5.6 0"/><path d="M5 12v8h14v-8M10 20v-5h4v5"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c1.3-3.6 4.2-5.5 7.5-5.5s6.2 1.9 7.5 5.5"/>',
    "users": '<circle cx="9" cy="8.5" r="3.5"/><path d="M2.5 20c1-3.2 3.6-5 6.5-5s5.5 1.8 6.5 5"/><path d="M15.5 5.2a3.5 3.5 0 0 1 0 6.6M18 15.3c1.7.7 2.9 2.3 3.5 4.7"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.8-3.8"/>',
    "file": '<path d="M14 3H6.5A1.5 1.5 0 0 0 5 4.5v15A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5V8z"/><path d="M14 3v5h5M8.5 13h7M8.5 16.5h5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    "sparkle": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 16l.7 1.8 1.8.7-1.8.7L19 21l-.7-1.8-1.8-.7 1.8-.7z"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.6v.1"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "cancel": '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>',
    "tag": '<path d="M3 12V4.5A1.5 1.5 0 0 1 4.5 3H12l9 9-9 9z"/><circle cx="7.5" cy="7.5" r="1.4"/>',
    "refund": '<path d="M4 4v5h5"/><path d="M4.6 14a8 8 0 1 0 1.9-8.3L4 9"/>',
    "alert": '<path d="M12 3.5l9.5 16.5h-19z"/><path d="M12 10v4.5M12 17.4v.1"/>',
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    "scissors": '<circle cx="6" cy="6.5" r="2.8"/><circle cx="6" cy="17.5" r="2.8"/><path d="M8.2 8.2L20 18M8.2 15.8L20 6"/>',
    "package": '<path d="M3.5 7.5L12 3l8.5 4.5v9L12 21l-8.5-4.5z"/><path d="M3.5 7.5L12 12l8.5-4.5M12 12v9"/>',
    "branch": '<path d="M3 6.5l6-2.5 6 2.5 6-2.5v13.5l-6 2.5-6-2.5-6 2.5z"/><path d="M9 4v13.5M15 6.5V20"/>',
    "download": '<path d="M12 4v11M7 10.5l5 5 5-5M5 20h14"/>',
    # order page (/o/, TICKET-047)
    "minus": '<path d="M5 12h14"/>',
    "chevron": '<path d="M6 9.5l6 6 6-6"/>',
    "link": '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1.2 1.2"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1.2-1.2"/>',
    "image": '<rect x="3" y="4.5" width="18" height="15" rx="2"/><circle cx="8.5" cy="9.5" r="1.6"/><path d="M21 16l-5-5-8.5 8.5"/>',
}


def icon(name):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
            + ICONS[name] + "</svg>")


def page_path(slug):
    """Public path relative to the language root."""
    if slug == "home":
        return ""
    if slug == "404":
        return "404.html"
    return slug + "/"


def href(lang, slug):
    return ("/en/" if lang == "en" else "/") + page_path(slug)


def out_file(lang, slug):
    base = ROOT / "en" if lang == "en" else ROOT
    if slug == "home":
        return base / "index.html"
    if slug == "404":
        return base / "404.html"
    return base / slug / "index.html"


def read_page(lang, slug):
    raw = (TOOLS / "pages" / lang / f"{slug}.html").read_text(encoding="utf-8")
    m = re.match(r"\s*<!--meta\s*(.*?)-->\s*", raw, re.S)
    meta = {}
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        raw = raw[m.end():]
    return meta, raw


def expand(text, lang, depth=0):
    def inc(m):
        name = m.group(1).strip()
        for p in (TOOLS / "partials" / lang / f"{name}.html", TOOLS / "partials" / f"{name}.html"):
            if p.exists():
                return expand(p.read_text(encoding="utf-8"), lang, depth + 1)
        raise SystemExit(f"missing partial {name} ({lang})")
    if depth > 5:
        raise SystemExit("partial recursion")
    text = re.sub(r"\{\{>\s*([\w-]+)\s*\}\}", inc, text)
    text = re.sub(r"\{\{icon:([\w-]+)\}\}", lambda m: icon(m.group(1)), text)
    vars_ = {"wa": WA, "mail": MAIL, "tel": TEL, "demo": S[lang]["cta.demo_href"],
             "root": "/en/" if lang == "en" else "/"}
    text = re.sub(r"\{\{(wa|mail|tel|demo|root)\}\}", lambda m: vars_[m.group(1)], text)
    text = re.sub(r"\{\{t:([\w-]+)\}\}", lambda m: MOCK[lang][m.group(1)], text)
    text = re.sub(r"\{\{link:([\w-]+)\}\}", lambda m: href(lang, m.group(1)), text)
    return text


def jsonld(lang):
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "Darjina",
        "alternateName": "دارجينا",
        "url": DOMAIN + "/",
        "logo": DOMAIN + "/assets/img/icon-512.png",
        "email": "info@darjina.com",
        "telephone": "+97336369493",
        "address": {"@type": "PostalAddress", "addressCountry": "BH"},
        "contactPoint": [{
            "@type": "ContactPoint", "telephone": "+97336369493", "email": "info@darjina.com",
            "contactType": "sales", "areaServed": ["BH", "SA", "AE", "KW", "QA", "OM"],
            "availableLanguage": ["ar", "en"],
        }],
    }
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def head(lang, slug, meta):
    s = S[lang]
    other = "en" if lang == "ar" else "ar"
    title = meta.get("title", "")
    desc = meta.get("description", s["description"])
    url = DOMAIN + href(lang, slug)
    is404 = slug == "404"
    og_img = DOMAIN + "/assets/img/og-image.jpg"
    og_alt = s["og_alt"]
    if is404 and lang == "ar":
        # ADR-0036 amendment 2 item 22 (BUG-095): the host answers every path link /o/<handle>[/<code>] with
        # this page (HTTP 404) and crawlers do not run the forwarder, so the title and the Open Graph and
        # Twitter tags are the order page's generic preview (texts meta.*); the visible body stays not-found.
        order = order_strings()["ar"]
        title = html.escape(order["meta.title"], quote=True)
        desc = html.escape(order["meta.description"], quote=True)
        og_alt = html.escape(order["meta.ogImageAlt"], quote=True)
        url = DOMAIN + "/o/"
    lines = [
        "<!doctype html>",
        f'<html lang="{lang}" dir="{s["dir"]}">',
        "<head>",
    ]
    if is404 and lang == "ar":
        # The host's 404 page (root only): the order page's path links land here (ADR-0036 section 2).
        lines.append(FORWARD_SCRIPT)
    lines += [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{title}</title>",
        f'<meta name="description" content="{desc}">',
    ]
    if is404:
        lines.append('<meta name="robots" content="noindex">')
    else:
        lines += [
            f'<link rel="canonical" href="{url}">',
            f'<link rel="alternate" hreflang="ar" href="{DOMAIN + href("ar", slug)}">',
            f'<link rel="alternate" hreflang="en" href="{DOMAIN + href("en", slug)}">',
            f'<link rel="alternate" hreflang="x-default" href="{DOMAIN + href("ar", slug)}">',
        ]
    lines += [
        '<meta name="theme-color" content="#0d1413">',
        '<link rel="icon" href="/favicon.ico" sizes="48x48">',
        '<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">',
        '<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">',
        '<link rel="manifest" href="/site.webmanifest">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{s["brand"]}">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{desc}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{og_img}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{og_alt}">',
        f'<meta property="og:locale" content="{s["locale"]}">',
        f'<meta property="og:locale:alternate" content="{s["locale_alt"]}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{title}">',
        f'<meta name="twitter:description" content="{desc}">',
        f'<meta name="twitter:image" content="{og_img}">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        f'<link rel="stylesheet" href="{FONTS[lang]}">',
        '<link rel="stylesheet" href="/assets/css/site.css">',
        "<script>document.documentElement.classList.add('js')</script>",
        '<script src="/assets/js/site.js" defer></script>',
        f'<script type="application/ld+json">{jsonld(lang)}</script>',
        "</head>",
    ]
    return "\n".join(lines)


def header(lang, slug):
    s = S[lang]
    other = "en" if lang == "ar" else "ar"
    other_slug = slug
    items = []
    for n in NAV:
        cur = ' aria-current="page"' if n == slug else ""
        items.append(f'<li><a href="{href(lang, n)}"{cur}>{s["nav." + n]}</a></li>')
    items.append(f'<li class="nav-mobile-cta"><a class="btn btn--light" href="{s["cta.demo_href"]}">'
                 f'{icon("chat")}{s["nav.cta_primary"]}</a></li>')
    return f"""<body>
<a class="skip-link" href="#main">{s["nav.skip"]}</a>
<header class="site-header" data-open="false">
  <div class="wrap header-inner">
    <a class="brand" href="{href(lang, "home")}"><img src="/assets/img/logo-horizontal.webp" width="131" height="44" alt="{s["logo_alt"]}"></a>
    <nav class="primary-nav" id="primary-nav" aria-label="{s["nav.aria"]}">
      <ul>
        {"".join(items)}
      </ul>
    </nav>
    <div class="header-actions">
      <a class="lang-link" href="{href(other, other_slug)}" hreflang="{other}" lang="{other}" data-lang-switch>{icon("globe")}<span>{s["nav.lang_switch"]}</span></a>
      <a class="btn btn--light header-cta" href="{s["cta.demo_href"]}">{s["nav.cta_primary"]}</a>
      <button class="nav-toggle" type="button" aria-controls="primary-nav" aria-expanded="false" aria-label="{s["nav.menu_open"]}" data-label-open="{s["nav.menu_open"]}" data-label-close="{s["nav.menu_close"]}"><span class="i-menu">{icon("menu")}</span><span class="i-close">{icon("close")}</span></button>
    </div>
  </div>
</header>"""


def footer(lang):
    s = S[lang]
    links = "".join(f'<li><a href="{href(lang, n)}">{s[key]}</a></li>' for n, key in FOOTER_LINKS)
    return f"""<footer class="site-footer on-dark">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <img src="/assets/img/logo-full-dark.webp" width="170" height="148" alt="{s["logo_alt"]}" loading="lazy">
        <p>{s["footer.about_text"]}</p>
        <p class="footer-availability">{icon("sparkle")}<span>{s["footer.availability"]}</span></p>
      </div>
      <nav aria-label="{s["footer.aria"]}">
        <h2>{s["footer.links_title"]}</h2>
        <ul>{links}</ul>
      </nav>
      <div>
        <h2>{s["footer.contact_title"]}</h2>
        <ul class="footer-contact">
          <li>{icon("mail")}<span>{s["footer.email_label"]} <a href="{MAIL}">info@darjina.com</a></span></li>
          <li>{icon("chat")}<span>{s["footer.phone_label"]} <a href="{WA}" class="ltr">+973 3636 9493</a></span></li>
          <li>{icon("map-pin")}<span>{s["footer.location"]}</span></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <p>{s["footer.copyright"]}</p>
      <p>{s["footer.made_in"]}</p>
    </div>
  </div>
</footer>
</body>
</html>
"""


# ---------- Public order page /o/ (TICKET-047) ----------

# Inline, first element of the root 404.html <head> (ADR-0036 section 2): /o/<handle>[/<code>] -> the real
# page /o/?h=<handle>[&m=<code>] (+ ?lang= and the #fragment); the page restores the clean path.
FORWARD_SCRIPT = (
    r'<script>(function(l){var m=/^\/o\/([^\/?#]+)(?:\/([^\/?#]+))?\/?$/.exec(l.pathname);if(!m)return;'
    r'document.documentElement.style.visibility="hidden";'
    r'function e(s){try{s=decodeURIComponent(s)}catch(x){}return encodeURIComponent(s)}'
    r'var g=/[?&]lang=(ar|en)(?:&|$)/.exec(l.search);'
    r'l.replace("/o/?h="+e(m[1])+(m[2]?"&m="+e(m[2]):"")+(g?"&lang="+g[1]:"")+l.hash)})(location)</script>'
)
ORDER_STRINGS_FILE = ROOT / "assets" / "js" / "order-strings.js"
ORDER_STRINGS_PREFIX = "window.ORDER_STRINGS = "
ORDER_FONTS = ("https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700"
               "&family=El+Messiri:wght@500;600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap")
# The 10 measurement points (ADR-0007 order, copy ids meas.p1..p10) and where the value chip sits on the
# 360 x 480 picture (designer's positions, docs/design/_build/wf/p_public.py VCHIP).
MEAS_POINTS = ["full_height", "upper_height", "shoulder_width", "sleeve_length", "sleeve_length_from_neck",
               "sleeve_width", "armhole", "bust_width", "waist_width", "hip_circumference"]
MEAS_CHIPS = [(134, 320), (198, 114), (158, 37), (77, 128), (286, 21), (296, 91), (230, 65), (60, 98),
              (164, 161), (162, 221)]


def order_strings():
    raw = ORDER_STRINGS_FILE.read_text(encoding="utf-8")
    body = raw[raw.index(ORDER_STRINGS_PREFIX) + len(ORDER_STRINGS_PREFIX):].strip()
    return json.loads(body.rstrip(";"))


def function_origin():
    """Origin of FUNCTION_URL in o/config.js (Content-Security-Policy connect-src / img-src)."""
    config = (ROOT / "o" / "config.js").read_text(encoding="utf-8")
    m = re.search(r'FUNCTION_URL:\s*"(https://[^/"]+)/', config)
    if not m:
        raise SystemExit("o/config.js: FUNCTION_URL must be an https URL")
    return m.group(1)


def abaya_svg(svg):
    """The abaya picture inline so its outline follows the CSS colour; decorative (the picture's label
    is on its wrapper)."""
    svg = re.sub(r"<!--.*?-->\s*", "", svg, flags=re.S).strip()
    svg = re.sub(r'<svg([^>]*?)\swidth="360" height="480"', r'<svg\1', svg, count=1)
    return svg.replace("<svg ", '<svg class="o-pic-svg" aria-hidden="true" focusable="false" ', 1)


def measurements_html():
    # assets/img/abaya-measurements.svg: copy of docs/design/assets/abaya-measurements.svg
    svg = (ROOT / "assets" / "img" / "abaya-measurements.svg").read_text(encoding="utf-8")
    pct = lambda x, y: f"left:{x / 3.6:.3f}%;top:{y / 4.8:.3f}%"
    spots, rows = [], []
    for n, key in enumerate(MEAS_POINTS, 1):
        a = re.search(rf'id="hs-{key}-anchor" cx="([\d.]+)" cy="([\d.]+)"', svg)
        if not a:
            raise SystemExit(f"abaya svg: no anchor for {key}")
        spots.append(f'<button type="button" class="o-hs" data-point="{key}" tabindex="-1" aria-hidden="true" '
                     f'style="{pct(float(a.group(1)), float(a.group(2)))}">{n}</button>')
        cx, cy = MEAS_CHIPS[n - 1]
        spots.append(f'<span class="o-vc" data-chip="{key}" aria-hidden="true" hidden style="{pct(cx, cy)}"></span>')
        rows.append(
            f'<div class="o-mr" data-point="{key}"><span class="o-mr-n" aria-hidden="true">{n}</span>'
            f'<span class="o-mr-lb"><label for="m-{key}" data-s="meas.p{n}"></label>'
            f'<small id="m-{key}-help" data-s="meas.p{n}Help"></small><span class="o-er" id="m-{key}-err" hidden></span></span>'
            f'<span class="o-mr-bx"><input id="m-{key}" type="text" inputmode="decimal" dir="ltr" autocomplete="off" '
            f'maxlength="6" aria-describedby="m-{key}-help m-{key}-err"><span class="o-unit" data-s="meas.unit"></span></span></div>')
    return (f'<div class="o-pic"><div class="o-pic-img" role="img" data-s-attr="aria-label=meas.pictureAlt">{abaya_svg(svg)}</div>'
            + "".join(spots) + '</div>\n<div class="o-ml">' + "".join(rows) + "</div>")


def size_picture_html():
    """The abaya picture of a ready-made order (TICKET-088, S-29.R2 to R7): assets/img/abaya-size.svg, a copy
    of docs/design/assets/abaya-size.svg (the garment outline only), inline so it follows the CSS colour; its
    ids are dropped (the measurement picture on the same page has the same `garment` id). order.js draws
    the size badge over it, centred on (142, 284) of the viewBox."""
    svg = (ROOT / "assets" / "img" / "abaya-size.svg").read_text(encoding="utf-8")
    if 'viewBox="0 0 360 480"' not in svg or 'id="size-slot" x="32" y="242" width="220" height="84"' not in svg:
        raise SystemExit("abaya-size.svg: viewBox or size slot changed; check the badge position in order.css")
    svg = re.sub(r'\sid="[^"]*"', "", abaya_svg(svg))
    return svg.replace('class="o-pic-svg"', 'class="o-szpic-svg"', 1)


def fill_texts(text, strings):
    """Write the Arabic text into every empty element with data-s="<id>" and the attributes named by
    data-s-attr="attr=<id>;..." (order.js rewrites the same places when the language changes)."""
    def get(sid):
        if sid not in strings:
            raise SystemExit(f"order page: unknown text id {sid}")
        return html.escape(strings[sid], quote=True)
    text = re.sub(r'<(\w+)(\s[^>]*?)?\sdata-s="([\w.]+)"([^>]*)></\1>',
                  lambda m: f'<{m[1]}{m[2] or ""} data-s="{m[3]}"{m[4]}>{get(m[3])}</{m[1]}>', text)
    text = re.sub(r'data-s-attr="([^"]+)"', lambda m: " ".join(
        f'{a}="{get(i)}"' for a, i in (p.split("=", 1) for p in m[1].split(";"))) + f' data-s-attr="{m[1]}"', text)
    left = re.findall(r'data-s="([\w.]+)"[^>]*></', text)
    if left:
        raise SystemExit(f"order page: data-s on an element with children or not filled: {left}")
    return text


def order_head(strings):
    s = S["ar"]
    origin = function_origin()
    csp = ("default-src 'self'; script-src 'self' https://challenges.cloudflare.com; "
           "frame-src https://challenges.cloudflare.com; "
           f"connect-src 'self' {origin} https://challenges.cloudflare.com; "
           f"img-src 'self' data: {origin}; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
           "font-src https://fonts.gstatic.com; object-src 'none'; base-uri 'none'; form-action 'none'")
    title = html.escape(strings["meta.title"], quote=True)
    desc = html.escape(strings["meta.description"], quote=True)
    og_img = DOMAIN + "/assets/img/og-image.jpg"
    return "\n".join([
        "<!doctype html>",
        '<html lang="ar" dir="rtl">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f'<meta http-equiv="Content-Security-Policy" content="{csp}">',
        '<meta name="robots" content="noindex, nofollow">',
        f"<title>{title}</title>",
        f'<meta name="description" content="{desc}">',
        '<meta name="theme-color" content="#0d1413">',
        '<link rel="icon" href="/favicon.ico" sizes="48x48">',
        '<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">',
        '<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{s["brand"]}">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{desc}">',
        f'<meta property="og:url" content="{DOMAIN}/o/">',
        f'<meta property="og:image" content="{og_img}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{html.escape(strings["meta.ogImageAlt"], quote=True)}">',
        f'<meta property="og:locale" content="{s["locale"]}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{title}">',
        f'<meta name="twitter:description" content="{desc}">',
        f'<meta name="twitter:image" content="{og_img}">',
        '<link rel="preconnect" href="https://fonts.googleapis.com">',
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        f'<link rel="stylesheet" href="{ORDER_FONTS}">',
        '<link rel="stylesheet" href="/assets/css/site.css">',
        '<link rel="stylesheet" href="/assets/css/order.css">',
        '<script src="/o/config.js" defer></script>',
        '<script src="/assets/js/order-strings.js" defer></script>',
        '<script src="/assets/js/order.js" defer></script>',
        "</head>",
    ])


def build_order_page():
    strings = order_strings()
    body = (TOOLS / "pages" / "o.html").read_text(encoding="utf-8")
    body = re.sub(r"^\s*<!--.*?-->\s*", "", body, flags=re.S)  # the source's own header comment
    body = body.replace("{{measurements}}", measurements_html())
    body = body.replace("{{abaya-size}}", size_picture_html())
    body = re.sub(r"\{\{icon:([\w-]+)\}\}", lambda m: icon(m.group(1)), body)
    body = fill_texts(body, strings["ar"])
    out = ROOT / "o" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(order_head(strings["ar"]) + '\n<body class="o-page">\n' + body.strip() + "\n</body>\n</html>\n",
                   encoding="utf-8", newline="\n")
    print("wrote", out.relative_to(ROOT))


def build():
    build_order_page()
    for lang in ("ar", "en"):
        for slug in PAGES:
            if not (TOOLS / "pages" / lang / f"{slug}.html").exists():
                print("skip (no source)", lang, slug)
                continue
            meta, body = read_page(lang, slug)
            body = expand(body, lang)
            note = meta.get("placeholder")
            banner = f'<p class="placeholder-note" role="note">{note}</p>\n' if note else ""
            html = "\n".join([head(lang, slug, meta), header(lang, slug),
                              f'{banner}<main id="main" tabindex="-1">', body.strip(), "</main>", footer(lang)])
            f = out_file(lang, slug)
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(html, encoding="utf-8", newline="\n")
            print("wrote", f.relative_to(ROOT))

    today = date.today().isoformat()
    urls = []
    for slug in PAGES:
        if slug == "404":
            continue
        for lang in ("ar", "en"):
            alts = "".join(
                f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{DOMAIN + href(l, slug)}"/>'
                for l in ("ar", "en"))
            alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{DOMAIN + href("ar", slug)}"/>'
            pr = "1.0" if slug == "home" else ("0.3" if slug in ("privacy", "delete-account") else "0.8")
            urls.append(f"  <url>\n    <loc>{DOMAIN + href(lang, slug)}</loc>\n    <lastmod>{today}</lastmod>"
                        f"\n    <priority>{pr}</priority>{alts}\n  </url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n",
        encoding="utf-8", newline="\n")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /content/\nDisallow: /o/\n\n"
        f"Sitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8", newline="\n")
    manifest = {
        "name": "Darjina", "short_name": "Darjina", "lang": "ar", "dir": "rtl",
        "start_url": "/", "display": "browser",
        "background_color": "#0d1413", "theme_color": "#0d1413",
        "icons": [{"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"}],
    }
    (ROOT / "site.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8", newline="\n")
    print("wrote sitemap.xml, robots.txt, site.webmanifest")


if __name__ == "__main__":
    build()
