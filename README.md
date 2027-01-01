# Community Complex website

Public website for the planned Community Complex, a five acre mosque complex
with madrasa, library, community centre, playground, Eidgah and big pond.
The project is self earned without donations, governed under a planned waqf
or trust deed with separate published accounts. Planning stage only. Nothing
is built or registered yet.

## Locked design

Tile and Turquoise, matched module by module to the approved concept.
Dark mode uses deep navy with turquoise tile and gold accents. Light mode
uses ivory with turquoise headings and gold buttons. Content and module
order stay identical in both themes. Hero, card and gift imagery is fresh
high resolution illustrative artwork generated to match the approved concept
slot by slot in subject, composition and palette, compressed to WebP at
retina sizes, then embedded as data URIs in assets/images.css so the site
ships complete in one text snapshot push. Imagery is labelled illustrative
artwork in the approved design language. No Bangladesh map is used anywhere
on this site. Playfair Display plus
Inter load from Google Fonts with strong system fallbacks.

## Structure

Clean directory routes: home, facilities, governance, accounts, about and
contact, plus a custom not found page, robots and sitemap. Internal links
stay relative. The network footer names Omor Consortium, Omor Foundation
and Fawzia Agro with independence stated. Footer links join once each site
is approved live.

## Live address plus domain switch

Live address: https://hriduan-workspace.github.io/community-complex/
One central switch lives in site.config.json under the key baseUrl. To move
to a custom domain later, change baseUrl to that domain, run
python3 tools/build.py, then redeploy. Canonical tags, Open Graph URLs,
structured data, share links, sitemap and robots all update together.
Internal links stay relative. The dummy base test in the suite proves the
switch with zero old base remaining.

## Run and test locally

Serve the folder with any static server, for example
python3 -m http.server from this directory. Run the suite with
python3 tests/test_site.py. The suite covers routes, links, canonical
shape, sitemap, comma rule, truth phrases, banned phrases, contrast in
both themes, embedded imagery, fonts, module order and the domain switch
on a temporary copy with a dummy base.

## Deployment boundary

Push and Pages verification happen only with Hriduan approval for that
update. Custom domain stays skipped until he chooses one.

## Change log

- v3.4.0, 2 January 2027. High resolution image upgrade. All eight images
  regenerated fresh at native 2048 pixel widths (gifts 1600) matching the
  approved Tile and Turquoise concept in subject, composition and palette,
  shipped as WebP data URIs at hero 1536 by 1380, cards 1536 by 480, gifts
  896 by 555, quality 78, images.css 2,010,752 bytes. Alt text and captions
  now read illustrative artwork in the approved design language. Layout,
  arch masks and dark plus light parity unchanged. No Bangladesh map used.

- v3.3.0, 2 January 2027. Correction cycle. Base URL moved to the renamed
  GitHub account address hriduan-workspace.github.io through the one
  central switch with zero old username URLs remaining. Footer audited at
  seven widths in both themes with stacked brand plus nav on tablet and
  phone, balanced subline wrapping, full width footer links with 44 pixel
  tap targets, stacked base lines. Header nav collapses earlier so nothing
  squeezes at laptop widths. Phone tables fit without sideways scrolling.
  Stats use an even three column grid on phones. Prayer link centres on its
  own row on phones. Hero buttons go full width on small phones. Card text
  clears the corner ornament at every width.

- v3.2.0, 2 January 2027. Minor fix cycle. Facilities wide pond card
  balanced with fuller honest copy, feature chips and a natural Discover
  position. Pond image corners use a gentle arch radius with a hairline
  frame. Notice copy reads naturally with labelled Not stated fields.
  Card image display widths capped at native crop widths with no upscale.

- v3.1.0, 1 January 2027. Visual audit fix cycle. Prayer bar gift labels
  stay on one line with shared baselines. Inner page heroes use the sharp
  home arch crop at a true arch aspect. Facilities grid finishes with a
  wide pond card. Card spacing tightened at native crop height. Hero
  caption contrast raised in both themes. Theme toggle swaps crescent
  and sun icons by theme. Header spacing balanced.

- v3.0.0, 1 January 2027. Correction rebuild. Real concept imagery cropped
  from the approved artwork replaces drawn scenes. Playfair Display plus
  Inter typography, tile pattern bands, arched cards, prayer bar with five
  gift draw cells, gifts and transparency duo, premium inner pages.
- v2.0.0, 1 January 2027. First live build with inline drawn artwork.
- v1.0.0, 31 December 2026. First local checkpoint.
