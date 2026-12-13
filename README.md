# darjina.com — marketing website

Static marketing site for **Darjina / دارجينا**, the app for abaya tailor shops in the GCC.
Arabic first (RTL) at the root, English (LTR) under `/en/`. Plain HTML + one CSS file + a tiny
vanilla JS file. No framework, no build step needed to host it.

## Structure

```
website/
  index.html                 Arabic home            (lang="ar" dir="rtl")
  features/ how-it-works/ about/ contact/ privacy/ delete-account/   Arabic pages (folder/index.html)
  404.html                   Arabic 404 (noindex)
  en/                        English mirror of every page + en/404.html (lang="en" dir="ltr")
  assets/css/site.css        the whole design system (logical properties, works for RTL and LTR)
  assets/js/site.js          mobile menu, language-choice memory, scroll reveal (respects reduced motion)
  assets/img/                logo, mark, favicons, Open Graph image
  favicon.ico  site.webmanifest  robots.txt  sitemap.xml
  content/ar/*.md  content/en/*.md   source copy from the copywriter / translator (not served pages)
  tools/                     optional page generator (see below); not needed by the host
  assets/logo-original.webp  the original logo file
```

Every page has: `<title>`, meta description, canonical (`https://darjina.com/...`), `hreflang`
alternates (ar, en, x-default = ar), Open Graph + Twitter card tags, JSON-LD `Organization`
(name, email, telephone +97336369493, url), skip link, one `<h1>`, landmark elements.
The language switch in the header links each page to its counterpart.

## How to edit content

The served HTML files are generated from page bodies plus a shared header/footer, so a nav or
footer change is made once:

1. Edit the page body in `tools/pages/<ar|en>/<page>.html` (the `<!--meta ... -->` block at the top
   holds the page title and meta description).
2. Shared pieces:
   - header, footer, `<head>`, nav labels, footer text, SEO defaults, icons: `tools/build.py`
     (the `S` dictionary holds the strings, copied from `content/<lang>/site.md`)
   - phone mock-ups and illustrations: `tools/partials/*.html`
   - text shown inside the phone mock-ups: `tools/mock_strings.json`
3. Rebuild: `python tools/build.py` (Python 3.8+, standard library only). It rewrites every page,
   `sitemap.xml`, `robots.txt` and `site.webmanifest`.

Placeholders in the body: `{{icon:name}}`, `{{> partial}}`, `{{t:key}}` (mock-up text),
`{{link:page}}` (language-aware URL), `{{wa}}`, `{{mail}}`, `{{tel}}`, `{{demo}}`.

A quick typo fix can also be made directly in the generated HTML, but it will be overwritten the
next time the generator runs, so prefer the source file.

Copy rules: the Arabic and English text is the copywriter's text from `content/*/*.md`, used as
written. Owner placeholders (`[يُحدَّد]`, `[TBD]`) are shown on purpose with a sand highlight
(`.tbd`) until the owner supplies the value.

## Palette (taken from the logo)

| Token | Hex | Use |
|---|---|---|
| `--ink` | `#0d1413` | logo background; header, footer, dark sections |
| `--teal-800` / `--teal-700` | `#1f4741` / `#285c54` | buttons and links on light (7:1 on paper) |
| `--sea` | `#4f8a80` | logo sea-green; decoration, large accents |
| `--sea-300` | `#8fc2b8` | accent text on dark |
| `--mint` | `#e4f1ee` | logo wordmark; light buttons, soft fills |
| `--paper` / `--surface` | `#f8fbfa` / `#ffffff` | light content sections, cards |
| `--text` / `--muted` | `#13201e` / `#475a56` | body text (AA on paper) |
| `--sand` / `--sand-ink` | `#d0ad74` / `#7a5820` | warm accent on dark / on light (eyebrows, focus ring) |

Focus ring: 3px sand outline on every interactive element. Motion is reduced to nothing under
`prefers-reduced-motion: reduce`.

## Fonts (Google Fonts, `display=swap`)

- Arabic pages: **El Messiri** (headings) + **IBM Plex Sans Arabic** (body).
- English pages: **Cormorant Garamond** (headings, echoes the logo's light serif) + IBM Plex Sans
  Arabic (its Latin glyphs are IBM Plex Sans) for body.
Each language loads only its own pair.

## Images

Made from `assets/logo-original.webp` (Pillow): `mark.webp/png` (figure, transparent, for dark
backgrounds only), `mark-512.*` (figure on the brand background), `logo-full.*` (transparent
stacked logo), `logo-full-dark.*` (stacked logo on the brand background, used in the footer),
`logo-horizontal.*` (header lock-up), `favicon-16/32.png`, `favicon.ico`, `apple-touch-icon.png`
(180), `icon-192/512.png`, `og-image.jpg/png` (1200x630). The transparent versions are cut from a
dark background, so use them on dark surfaces only. App screens are drawn in HTML/CSS
(`tools/partials/mock-*.html`), no screenshots or stock photos.

## Deployment

Pure static files: upload the `website/` folder to any static host (Netlify, Cloudflare Pages,
GitHub Pages, S3 + CloudFront, nginx...). Notes:

- Serve from the domain root (`https://darjina.com/`): links and assets use root-relative paths.
- Configure the host's 404 page to `/404.html` (most hosts pick it up automatically).
- `tools/`, `content/` and `README.md` are not needed online (robots.txt already disallows the
  first two); exclude them from the upload if the host allows.
- Long cache for `/assets/`; short cache for `*.html`.
- `sitemap.xml` uses today's date as `lastmod`; rerun the generator after edits.
- Local preview: `python -m http.server 8000` inside `website/`, then open http://localhost:8000/.

## Public order page `/o/` (TICKET-047, ADR-0036; TICKET-051, ADR-0037; TICKET-055, ADR-0038)

One static page for every shop's online orders: `https://darjina.com/o/<instagram handle>[/<model code>]`
and the ad-safe form `https://darjina.com/o/?h=<handle>[&m=<code>]` (HTTP 200; use it for paid ads).

How it works:
- GitHub Pages has no rewrites, so a path link hits `404.html`. Its first `<head>` element (written by
  `tools/build.py`) matches `^/o/([^/?#]+)(?:/([^/?#]+))?/?$` and calls `location.replace('/o/?h=…&m=…')`
  (keeps `?lang=` and the `#fragment`). `/o/index.html` lowercases handle and code, restores the clean
  path with `history.replaceState`, then loads the shop's public document from the Edge Function
  `online-order` (GET) and sends the request (POST). No Supabase key is used.
- Link previews (ADR-0036 amendment 2 item 22): crawlers do not run the forwarder and get the root
  `404.html` (HTTP 404) for a path link, so its `<title>`, description, Open Graph and Twitter tags are
  the order page's generic preview (`meta.*` texts, `og:url` `/o/`); its visible body stays the
  not-found page. `en/404.html` keeps its own not-found tags. The ad-safe link (HTTP 200) always previews.
- Files: `tools/pages/o.html` (page source, text ids) -> `o/index.html` (noindex, not in the sitemap,
  `Disallow: /o/` in robots.txt, Content-Security-Policy), `assets/js/order.js` (vanilla, no framework),
  `assets/js/order-strings.js` (texts, generated: `python tools/gen_order_strings.py` reads
  `docs/design/_build/web_copy.py` of the main repository; then `python tools/build.py`),
  `assets/css/order.css`, `assets/img/abaya-measurements.svg` (copy of the design asset, inlined),
  `o/config.js`.
- The model is named by a catalogue model or an Instagram post link; the page never asks for photos and
  never sends a `photos` key (TICKET-051, ADR-0037 section 1). A shop without listed models shows the
  Instagram link field alone (no one-option radio), with its own required error (`err.instagramRequired`).
- Model price (ADR-0037 section 2): card, sheet and chosen-model card show `model.price`
  ("السعر: 25.000 BHD" / "Price: 25.000 BHD"): `from_price` (the key keeps its name; it means the exact
  price) in `from_price_currency` with `minor_units`, the ISO code after the amount, both in one LTR
  isolate. A model without a price (null or 0, possible only before DB batch 11) shows no price line.
- Stock and totals (TICKET-055, ADR-0038 sections 1, 4, 5; BR-120, BR-122, BR-125):
  - The price is drawn prominently (label small, amount 19 px bold, 22 px on the chosen-model card and in
    the sheet; roles `web.price.*` of design-tokens section 10).
  - With 2 or more pieces of a priced model a total box follows the stepper (`form.total`, `form.totalCalc`),
    also on the confirmation (`confirm.summaryPieces` + price or total) and in the WhatsApp text
    (`wa.modelPieces`). Totals are computed on integer minor units (one half-up rounding), never floats.
    WhatsApp template (deck group note): priced model 2+ `wa.modelPieces`, model without a price 2+
    `wa.modelPiecesNoTotal`, model 1 `wa.model`, Instagram link 1 `wa.instagram`, 2+ `wa.instagramPieces`.
  - `available_pieces` of a model (0..99, null = unlimited, absent from a batch 11 function = unlimited)
    caps the stepper at min(99, available); 1 to 5 show «only N left» (`model.left*`), 6 to 98 say
    `form.piecesCap` once the cap is reached.
  - `409 stock_insufficient` with `available` > 0: the pieces are lowered and capped there,
    `send.stockShort` shows above the button, the customer sends again herself; with 0 (or the model
    gone from a re-read when the answer has no `available`) the model leaves the grid, the choice is
    cleared and the friendly note tops the form (`gone.*`, `send.soldOut*`). Every other value stays. The
    next send gets a new `client_request_id` (the refused one stored nothing); a lost answer still
    resends the same id. A batch 11 function answers this case with its generic error (`send.server`).
    When the refused model is no longer her choice (she picked another model or the Instagram link while
    sending, S-29b.23), only the refused model is updated on the page, her choice and pieces (within its
    cap) stay, and `send.stockChangedChoice` shows above the button instead.
  - A model link that cannot be ordered (`model_unavailable`: sold out, inactive, no price, unknown)
    shows one friendly note under the hero (`gone.title`, `gone.body`, or `gone.bodyNoModels` when the
    shop lists no model), then the shop's models and the form without a preselected model.
- Ready-made models sold by size (TICKET-088, ADR-0048 sections 5, 8, 10; BR-221, BR-222, BR-229; design
  `docs/design/ready-made-sizes.md` section 8, S-29.R1 to R8):
  - A model entry with `kind: "READY_MADE"` carries `sizes` (`[{size_code, available_pieces}]`, codes of the
    form `^[0-9A-Z]{1,4}$` in the function's order, pieces 0..99 or null = unlimited). Its card, the sheet and
    the chosen-model card show «جاهزة» (`size.readyTag`); card and sheet add `size.cardSizes` with the sizes
    that still have pieces (each code an LTR isolate, `FREE` = `size.free`). No model-level «only N left»
    for it (stock is per size). A ready-made model whose every size is at 0 is not listed (its link shows
    `gone.*`).
  - Chosen: the size fieldset (`size.*`) replaces the measurements section, right after the model question:
    chips (sold out struck, disabled, own label `size.chipSoldOutLabel`; «آخر …» `size.chipLeft*` for 1..5),
    a FREE-only model preselected, and the abaya picture (`assets/img/abaya-size.svg`, a copy of
    `docs/design/assets/abaya-size.svg`, inlined by build.py without its ids) with the size badge centred
    on (142, 284) of its viewBox, never mirrored (`size.pictureEmpty` until a size is chosen). Pieces 1 to
    min(99, size); `model.left*` for 1..5, `form.piecesCapSize` at a 6..98 cap; the total as before. The
    desired date may be today (`min_desired_date_ready_made`; the made-to-measure minimum when absent).
  - The POST adds `size_code` and always `measurement_mode: "SHOP"` without measurements for a ready-made
    model; never a size for a made-to-measure model.
  - Refusals: no size → `err.sizeRequired` (also `422 size_required`, after a re-read); `409
    stock_insufficient` for the size: a count above 0 lowers the pieces (`send.sizeStockShort` above the
    button), 0 marks the chip sold out and clears the choice (`send.sizeSoldOut` at the fieldset), no size
    left → the friendly note as for any sold-out model; a 409 for a size missing from the document counts
    as sold out for that size (never «only N left» without a chip); `422 size_not_offered` re-reads the
    document and, even when the re-read (or a failed re-read) still lists it, removes the size sent (the
    chip and the choice go, `send.sizeUnavailable`; no size with pieces left → the friendly note). Every
    typed value stays; nothing is resent by itself; after `size_required` / `size_not_offered` the next
    send has a new `client_request_id` (nothing was stored).
  - Document re-read (failing image, refusals): a chosen size that sold out or left is cleared with
    `send.sizeSoldOut` / `send.sizeUnavailable`; pieces above the size's stock are lowered to it with the
    cap note above the button (`form.piecesCapSize`). The chosen-model card shows the sizes line too.
  - Confirmation: `confirm.summarySize` after the model line; WhatsApp `wa.modelSize` (1 piece) or
    `wa.modelSizePieces`; with 2+ pieces and no total (never for a listed model) `wa.modelPiecesNoTotal`
    followed by the size line `confirm.summarySize` (the deck has no sized no-total template).
  - A function answer without `kind` / `sizes` (before TICKET-085): every model is made to measure and the
    page is exactly as before.
  - `order-strings.js` now also carries the six ids of ADR-0041 (`branch.*`, `privacy.*`, TICKET-068, not
    used yet): the strings file holds every id of the web copy deck (the deck test compares them).
- Owner-written texts are always written as text (`textContent`), never parsed as markup.
- A new `client_request_id` whenever the form content changes; a resend of the unchanged form (lost
  answer, bot check failed, rate limit) reuses it, with a fresh Turnstile token each time; a stock or
  size refusal stored nothing, so the next send has a new one. Switching the
  page language does not change the content (the language is still sent).
- Inside another site's frame the page shows "not available" and never the form. A function that is not
  deployed (platform 404) or that cannot be reached twice in a row (also how a CORS refusal looks) shows
  "not available" too. A failing image (signed links expire after an hour) re-reads the document, at
  most once a minute.
- Only third-party script: Cloudflare Turnstile. `localStorage` only for the language choice.
- Test (no browser): `node tools/test_order.mjs` after `python tools/build.py`. It also compares the
  strings and the four WhatsApp examples with the main repository's `docs/design/copy-online-order-page.md`
  (skipped when the website folder is checked out on its own).

Values in `o/config.js`:
- `FUNCTION_URL` = `https://xfdrusgoqxohdxjzmucf.supabase.co/functions/v1/online-order` (final; the CSP
  is built from it, so rebuild after a change).
- `TURNSTILE_SITE_KEY`: the widget's public site key (set). If it is ever put back to the placeholder
  `__TURNSTILE_SITE_KEY__`, the page loads no widget and every send shows "We could not confirm that a
  person sent this request".

Already done (nothing to do): the Turnstile widget exists (hostnames `darjina.com`, `www.darjina.com`),
its public site key is in `o/config.js` (commit caa72a6) and its secret key is the Edge Function secret
`TURNSTILE_SECRET_KEY`.

Product owner, release order for this version (TICKET-088, ready-made models; ADR-0048 section 8; a
push publishes darjina.com). This page works with the function before and after TICKET-085 (no `kind` =
every model made to measure, the page as before), so it may go live any time after step 1; it must be
live before an owner lists a ready-made model, because the page live today shows such a model without
a size picker and its orders are refused (`422 size_required`, shown as "could not be sent").
1. Main repository: redeploy the Edge Function `online-order` (TICKET-085) with Verify JWT off and run its
   checks (`supabase/functions/README.md`, "Redeploy for batch 16").
2. Main repository: run DB script 16 (`supabase/manual/16_ticket084_ready_made_sizes.sql`), then its probe
   `supabase/scripts/post16-anon-check.ps1 -Mode post16`.
3. This repository: `python tools/build.py`, `node tools/test_order.mjs`, then (only with the product
   owner's approval) `git push origin main` (the remote `origin` is the darjina-site repository).
4. The app (TICKET-086/087) and the merge of `next` into `main` follow their own tickets.
5. On a phone: open `https://darjina.com/o/<handle>` (made-to-measure models as before; a ready-made
   model's «جاهزة» tag and sizes), a ready-made model link (size chips, sold-out size struck, «آخر …»,
   the abaya picture with the chosen size, pieces capped by the size, today allowed as the date), a
   FREE-only model (preselected), and send one sized test request (confirmation and WhatsApp text with
   the size), then reject it in the app (its pieces come back to that size).

Earlier releases (batch 12 stock, TICKET-055; batch 11, TICKET-051) are live; their steps are in the git
history of this file.
