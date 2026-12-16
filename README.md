# julessaunders.com

Static site, first version. Built from the approved design boards in `design/` by `build.py`, which writes the pages into `public/`.

- Rebuild: `python3 build.py` (needs Python 3 and Node for reading the design data)
- Hosting: Vercel, serving `public/` with clean URLs (`vercel.json`)
- Brand artwork: `public/brand/` (finished Momo Signature wordmarks)

Left out until their text and decisions are ready: About, Thinking, Contact, Sona, Subscribe, photography, social links.

## Contact

Every "Start a conversation" button and link (home, Working together, Manifesto, Building, footers, /privacy, creator pages) uses `creators/shared.json` "contact". Change the label or URL there to point it somewhere else, such as an email address.

## Ventures and services

The order, addresses and icons of the ventures (`public/ventures/`) are set once in `build.py` `VENTURES` and used by the footer and the "I build, not just advise." row on Working together. Services are described only on daringexploit.com: the personal site is about Jules (track record, ventures, thinking) and Working together hands client work off to Daring Exploit. The Hummo icon is a placeholder until the real one is supplied. The direct email is `creators/shared.json` "contact.email".

## Creator landing pages

`/kybernaut` is the first of a reusable creator landing page template for visitors arriving from independent products.

- `creators/shared.json`: sections every creator page shares (identity, Intentional Progress, other projects, social profiles, subscription, Daring Exploit, sona).
- `creators/<slug>.json`: the product's own introduction, story, imagery and SEO text. Copy `kybernaut.json` to start a new page such as `hummo.json`.
- `python3 creator.py` builds every creator page plus `/privacy` (build.py also runs it). `NODE_PATH=$(npm root -g) node og.js <slug>` renders its 1200×630 sharing image to `public/creators/<slug>/og.png`.
- Images go in `public/creators/<slug>/` and are referenced from the config.
- Unfinished features stay hidden: a social profile with no `url`, the subscription form until `subscribe.action` is set, the sona section until `sona.url` is set, and any portrait, story media or project image until its path is set. The current product is left out of "other projects" automatically.
- Sona: `creator.sona_embed()` renders the Sonaverse inline embed (config in `creators/shared.json` "sona.embed"). It is on the home page only; a creator page opts in with `"sona": true`.
- Analytics: Vercel Web Analytics (cookieless), now on every page. Custom events: `Sona View`, `Sona Start`, `Social Click`, `Project Click`, `Manifesto Click`, `Enquiry Start`, `Email Subscribe`, `Sona Start`, `Source Article Click`, `CTA Click`, `Home Click`, each with `page`, `placement` and the visit's UTM values. Link from Kybernaut placements like `/kybernaut?utm_source=kybernaut&utm_medium=referral&utm_content=creator_note`.

## Google Analytics

Every page has a small cookie banner (`creator.BANNER`). Google Tag Manager container `GTM-PMFV3HT3` (`creator.GTM_HEAD`) loads only after the visitor accepts; until then nothing from Google loads. The choice is stored in localStorage as `cookie-consent` (`accepted` / `declined`) and can be changed at `/privacy#cookies`. Consent mode defaults are all denied, and advertising storage is never granted.
The same custom events sent to Vercel are pushed to the `dataLayer` in snake_case (`social_click`, `project_click`, `manifesto_click`, `enquiry_start`, `sona_view`, `sona_start`, `cta_click`, `home_click`, `source_article_click`) with `page`, `placement` and UTM values. GA4 tags and triggers for them are configured in the GTM container, not in this repo.

## Domain

The site lives at https://julessaunders.com. The address is set once, in `creators/shared.json` "site", and flows into canonical URLs, Open Graph tags, structured data, the sharing images, `sitemap.xml` and `robots.txt`. `vercel.json` sends juliansaunders.net, www.juliansaunders.net and www.julessaunders.com to the same path on julessaunders.com with a permanent (308) redirect.
