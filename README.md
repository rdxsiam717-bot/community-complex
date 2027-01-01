# Community Complex website

Public website for the planned Community Complex, a five acre mosque complex
with madrasa, library, community centre, playground, Eidgah and big pond.
The project is self earned without donations, governed under a planned waqf
or trust deed with separate published accounts. Planning stage only. Nothing
is built or registered yet.

## Locked design

Tile and Turquoise. Dark mode uses deep navy with turquoise tile and gold
accents. Light mode uses ivory with turquoise headings and gold buttons.
Content and module order stay identical in both themes. Imagery is inline
SVG illustrative artwork in the approved arch and tile language, so the site
ships complete with zero external requests.

## Structure

Clean directory URLs with relative internal links throughout.

- `/` home with hero arch, gift draw bar and space cards
- `/facilities/` the seven planned spaces
- `/governance/` ownership, trustees and automatic operation
- `/accounts/` separate published accounts plan
- `/about/` purpose and current stage
- `/contact/` visit and contact details once confirmed
- `404.html` custom not found page, never linked in navigation

## One place to change the public address

Every public URL comes from one value: `baseUrl` in `site.config.json`.
Current value: `https://rdxsiam717-bot.github.io/community-complex/`

To connect a custom domain later:

1. Edit `baseUrl` in `site.config.json` to the new address.
2. Run `python3 tools/build.py`.
3. Redeploy the repository root.

Canonical tags, Open Graph URLs, structured data, share links, `sitemap.xml`
and `robots.txt` all update together. Internal links and assets stay
relative, so nothing else changes.

## Run locally

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000/`.

## Tests

```bash
python3 tests/test_site.py
```

The suite checks routes, relative link resolution, clean URLs, unique titles,
canonical shape, sitemap exactness, copy rules, truth statements, contrast in
both themes, theme parity hooks, overflow guards and page weight. It also
proves the domain switch path on a temporary copy with a dummy base address.

## Deployment state

GitHub Pages from the `main` branch root. Custom domain intentionally not
connected yet. Push only with Hriduan approval for that update.

## Interlinks

The footer names Omor Consortium, Omor Foundation and Fawzia Agro with roles
stated. Links join once those sites are approved live. The complex stays
independent with separate governance and separate accounts.

## Change log

- v2.0.0, 1 January 2027: rebuilt from scratch to match the approved Tile
  and Turquoise concept. Hero arch scene, five prayer gift draw bar, six
  space cards, gifts and transparency wide cards, central base URL config
  with generator script, full test suite.
- v1.0.0, 31 December 2026: first local checkpoint, kept as backup outside
  this repository.
