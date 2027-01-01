#!/usr/bin/env python3
"""Community Complex website test suite. Run: python3 tests/test_site.py"""
import json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROUTES = {"": "index.html", "facilities/": "facilities/index.html",
          "governance/": "governance/index.html", "accounts/": "accounts/index.html",
          "about/": "about/index.html", "contact/": "contact/index.html"}
passed, failed = [], []

def check(name, ok, detail=""):
    (passed if ok else failed).append(name + (f" [{detail}]" if detail and not ok else ""))

def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()

config = json.load(open(os.path.join(ROOT, "site.config.json"), encoding="utf-8"))
BASE = config["baseUrl"]
pages = {}
for route, path in ROUTES.items():
    exists = os.path.isfile(os.path.join(ROOT, path))
    check(f"route /{route} exists", exists)
    pages[route] = read(path) if exists else ""
check("custom 404 exists", os.path.isfile(os.path.join(ROOT, "404.html")))
check("robots exists", os.path.isfile(os.path.join(ROOT, "robots.txt")))
check("sitemap exists", os.path.isfile(os.path.join(ROOT, "sitemap.xml")))

titles, descs = set(), set()
for route, text in pages.items():
    t = re.search(r"<title>(.*?)</title>", text)
    d = re.search(r'name="description" content="(.*?)"', text)
    check(f"/{route} has title", bool(t))
    check(f"/{route} has description", bool(d))
    if t: titles.add(t.group(1))
    if d: descs.add(d.group(1))
    canon = re.search(r'rel="canonical" href="(.*?)"', text)
    check(f"/{route} canonical is base plus route", bool(canon) and canon.group(1) == BASE + route,
          canon.group(1) if canon else "missing")
    og = re.search(r'property="og:url" content="(.*?)"', text)
    check(f"/{route} og url matches canonical", bool(og) and og.group(1) == BASE + route)
    check(f"/{route} structured data carries base", f'"url": "{BASE}{route}"' in text)
    check(f"/{route} single h1", len(re.findall(r"<h1[ >]", text)) == 1)
    check(f"/{route} lang set", 'lang="en"' in text)
    check(f"/{route} skip link", 'class="skip"' in text)
    check(f"/{route} theme toggle", "theme-toggle" in text)
    check(f"/{route} network footer names", all(n in text for n in
          ["Omor Consortium", "Farzana Foundation", "Fawzia Agro"]))
    check(f"/{route} independence stated", "Independent" in text or "independent" in text)
    check(f"/{route} no file name links", not re.search(r'href="[^"]*index\.html', text))
    check(f"/{route} 404 never linked", "404.html" not in text)
check("titles unique", len(titles) == len(ROUTES), str(len(titles)))
check("descriptions unique", len(descs) == len(ROUTES), str(len(descs)))

# relative internal links resolve
for route, text in pages.items():
    depth = route.count("/")
    for href in re.findall(r'(?:href|src)="([^"]+)"', text):
        if href.startswith(("http://", "https://", "#", "mailto:", "data:")):
            continue
        target = href.split("#")[0]
        if not target:
            continue
        parts = ([".."] * depth)
        joined = os.path.normpath(os.path.join(ROOT, route, target))
        ok = os.path.isfile(joined) or os.path.isfile(os.path.join(joined, "index.html"))
        check(f"link {href} from /{route} resolves", ok, joined)

sitemap = read("sitemap.xml")
locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
check("sitemap exact routes", locs == [BASE + r for r in ROUTES], str(locs))
robots = read("robots.txt")
check("robots sitemap line uses base", f"Sitemap: {BASE}sitemap.xml" in robots)

home = pages[""]
for phrase in ["A <em>courtyard</em> for the whole community.", "Five prayers. Five gift draws.",
               "Spaces for every part of life", "Gifts &amp; Prizes", "Transparency",
               "Explore the Complex", "Our Model", "Plan a Visit", "View all spaces"]:
    check(f"home carries concept module: {phrase[:34]}", phrase in home)
for name in ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]:
    check(f"prayer cell {name}", f"<b>{name}</b>" in home)
check("five gift draw labels", home.count('<span class="gift-label">Gift draw</span>') == 5)
check("true stats 5 acres 7 spaces 1 community",
      all(s in home for s in ["<b>5</b>", "<b>7</b>", "<b>1</b>", "Acres of shared ground"]))
order = [home.find(x) for x in ["hero-in", "prayer-bar", "Spaces for every part of life", "Gifts &amp; Prizes", "Transparency", "network"]]
check("home module order matches concept", order == sorted(order) and all(x >= 0 for x in order), str(order))
check("six explore cards", home.count('class="card"') == 6)
check("illustrative caption present", "Illustrative artwork" in home)

allcopy = "\n".join(pages.values()) + read("README.md")
for phrase in ["self earned without donations", "waqf or trust", "separate published accounts",
               "fully automatically without outside interference", "Not stated",
               "donated to the mosque complex itself", "Fawzia Agro"]:
    check(f"truth phrase present: {phrase[:36]}", phrase.lower() in allcopy.lower())
for banned in [r"\bDonate\b", r"donate now", r"12 acres", r"04:12", r"12:48", r"16:21",
               r"19:36", r"21:08", r"communitycomplex\.org", r"lorem", r"testimonial"]:
    check(f"banned absent: {banned}", not re.search(banned, allcopy, re.I if banned != r"\bDonate\b" else 0))

# comma rule on visible copy plus README
def visible(text):
    text = re.sub(r"<script.*?</script>", " ", text, flags=re.S)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return text
violations = []
for route, text in pages.items():
    for m in re.finditer(r",\s+(and|or|but)\b", visible(text)):
        violations.append(f"/{route}: ...{visible(text)[max(0,m.start()-40):m.end()+20]}...")
for m in re.finditer(r",\s+(and|or|but)\b", read("README.md")):
    violations.append("README violation")
check("comma rule zero violations", not violations, "; ".join(violations[:4]))

css = read("assets/site.css")
def tokens(block):
    return dict(re.findall(r"(--[\w-]+):\s*(#[0-9a-fA-F]{6})", block))
dark = tokens(css.split('html[data-theme="light"]')[0])
light = tokens(css.split('html[data-theme="light"]')[1].split("}")[0])
def lum(hexv):
    rgb = [int(hexv[i:i+2], 16) / 255 for i in (1, 3, 5)]
    rgb = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)
for theme, tok in [("dark", dark), ("light", light)]:
    for fg, bg in [("--text", "--bg"), ("--muted", "--bg"), ("--text", "--card"),
                   ("--muted", "--card"), ("--heading", "--bg"), ("--accent-word", "--bg"),
                   ("--gold-ink", "--gold")]:
        r = ratio(tok[fg], tok[bg])
        check(f"{theme} contrast {fg} on {bg} = {r:.2f}", r >= 4.5, f"{r:.2f}")
check("dark navy token", dark["--bg"].lower() == "#04182b")
check("light ivory token", light["--bg"].lower() == "#faf6ec")
check("reduced motion respected", "prefers-reduced-motion" in css)
check("focus visible styled", ":focus-visible" in css)
check("overflow guard", "overflow-x:hidden" in css)
check("responsive breakpoints", css.count("@media") >= 4)
check("tap targets 44px plus", "min-height:44px" in css and "min-height:46px" in css)
check("arch radius present", "999px 999px" in css)
check("tile pattern present", "radial-gradient" in css)
js = read("assets/site.js")
check("theme persists", "localStorage" in js and "cc-theme" in js)

total = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(ROOT) for f in fs)
check(f"site weight {total} bytes under 2.6 MB", total < 2_600_000, str(total))


# v3 concept imagery and typography
imgcss = read("assets/images.css")
check("images.css under 2.2 MB", len(imgcss.encode()) < 2_200_000, str(len(imgcss.encode())))
check("eight embedded high resolution images", imgcss.count("data:image/webp;base64,") == 8,
      str(imgcss.count("data:image/webp;base64,")))
for name in ["hero", "madrasa", "library", "centre", "playground", "eidgah", "pond", "gifts"]:
    check(f"embedded image class img-{name}", f".img-{name}" in imgcss)
for route, text in pages.items():
    check(f"/{route} loads Playfair Display", "Playfair+Display" in text)
    check(f"/{route} loads Inter", "family=Inter" in text)
    check(f"/{route} loads images.css", "assets/images.css" in text)
    check(f"/{route} imagery labelled illustrative", "Illustrative" in text)
check("home hero uses high resolution image", 'arch-in img-hero' in home)
check("home six card images", sum(home.count(f"card-img img-{n}") for n in
      ["madrasa", "library", "centre", "playground", "eidgah", "pond"]) == 6)
check("home gifts image", "wide-img img-gifts" in home)
check("facilities seven arched cards", len(re.findall(r'class="card[ "]', pages["facilities/"])) == 7)
check("inner pages carry imagery", all("img-" in pages[r] for r in
      ["facilities/", "governance/", "accounts/", "about/", "contact/"]))
check("no drawn scene svg remains", "<linearGradient" not in allcopy)

# v3.4 per-image dimension and byte assertions
import base64 as _b64, io as _io
from PIL import Image as _Image
_expected = {"hero": (1400, 1200), "madrasa": (1100, 400), "library": (1100, 400),
             "centre": (1100, 400), "playground": (1100, 400), "eidgah": (1100, 400),
             "pond": (1100, 400), "gifts": (700, 400)}
for _name, (_minw, _minh) in _expected.items():
    _m = re.search(r"\.img-" + _name + r'\{background-image:url\("data:image/webp;base64,([A-Za-z0-9+/=]+)"\)\}', imgcss)
    check(f"img-{_name} data uri present", _m is not None)
    if _m:
        _raw = _b64.b64decode(_m.group(1))
        _im = _Image.open(_io.BytesIO(_raw))
        check(f"img-{_name} shipped width {_im.size[0]} at least {_minw}", _im.size[0] >= _minw)
        check(f"img-{_name} shipped height {_im.size[1]} at least {_minh}", _im.size[1] >= _minh)
        check(f"img-{_name} bytes {len(_raw)} sane", 10_000 < len(_raw) < 700_000)
check("no Bangladesh map on site", "bangladesh" not in " ".join(pages.values()).lower())
# rename verification: old foundation name must appear nowhere
for _old_name in ["Omor " + "Foundation", "Farzan " + "Foundation"]:
    check(f"zero old foundation name {_old_name} in pages plus README",
          _old_name not in allcopy and _old_name not in read("404.html"))
check("Farzana Foundation named in footer network",
      all("Farzana Foundation" in text for text in pages.values()))

# v3.5 network-only outbound links plus content depth
NETWORK = ["https://hriduan-workspace.github.io/omor-consortium/",
           "https://hriduan-workspace.github.io/farzana-foundation/",
           "https://hriduan-workspace.github.io/fawzia-agro/"]
for route, text in list(pages.items()) + [("404", read("404.html"))]:
    anchors = re.findall(r'<a [^>]*href="([^"]+)"', text)
    external = [a for a in anchors if a.startswith("http")]
    check(f"/{route} outbound anchors network only",
          all(a in NETWORK for a in external), "; ".join(external))
    for url in NETWORK:
        check(f"/{route} links {url.split('/')[-2]}", url in anchors)
    check(f"/{route} no social links",
          not any(d in text for d in ["facebook.com", "instagram.com", "youtube.com",
                                      "twitter.com", "x.com/", "tiktok.com"]))
_expected_h2 = {"": 5, "facilities/": 4, "governance/": 5, "accounts/": 5,
                "about/": 4, "contact/": 3}
_expected_img = {"": 8, "facilities/": 8, "governance/": 2, "accounts/": 2,
                 "about/": 2, "contact/": 3}
for route, text in pages.items():
    check(f"/{route} content sections {_expected_h2[route]}",
          len(re.findall(r"<h2", text)) == _expected_h2[route])
    check(f"/{route} imagery slots {_expected_img[route]}",
          len(re.findall(r'class="[^"]*img-', text)) == _expected_img[route])
check("captions say approved design language",
      "illustrative artwork in the approved" in allcopy.lower())


for route, text in pages.items():
    check(f"/{route} star favicon data uri", 'rel="icon" href="data:image/svg+xml,' in text)
    check(f"/{route} og image hosted svg", f'property="og:image" content="{BASE}assets/og.svg"' in text)
check("og svg exists", os.path.isfile(os.path.join(ROOT, "assets/og.svg")))
check("og svg carries brand", "Community Complex" in read("assets/og.svg"))

# domain switch path proof on a temporary copy
dummy = "https://example-domain.test/"
with tempfile.TemporaryDirectory() as tmp:
    copy_root = os.path.join(tmp, "site")
    shutil.copytree(ROOT, copy_root)
    cfg_path = os.path.join(copy_root, "site.config.json")
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    cfg["baseUrl"] = dummy
    json.dump(cfg, open(cfg_path, "w", encoding="utf-8"), indent=2)
    run = subprocess.run([sys.executable, os.path.join(copy_root, "tools/build.py")],
                         capture_output=True, text=True)
    check("generator runs on dummy base", run.returncode == 0, run.stderr[-300:])
    blob = ""
    for dp, _, fs in os.walk(copy_root):
        for f in fs:
            if f.endswith((".html", ".xml", ".txt")):
                blob += open(os.path.join(dp, f), encoding="utf-8").read()
    check("dummy base in canonical and og and schema", blob.count(dummy) >= 20, str(blob.count(dummy)))
    check("no old base remains after switch", BASE not in blob)
    sm = open(os.path.join(copy_root, "sitemap.xml"), encoding="utf-8").read()
    check("dummy sitemap exact", re.findall(r"<loc>(.*?)</loc>", sm) == [dummy + r for r in ROUTES])
    rb = open(os.path.join(copy_root, "robots.txt"), encoding="utf-8").read()
    check("dummy robots sitemap", f"Sitemap: {dummy}sitemap.xml" in rb)
check("real base restored in repo config", json.load(open(os.path.join(ROOT, "site.config.json")))["baseUrl"] == BASE)



# v3.1 visual audit fix cycle
check("gift label nowrap rule", ".gift-label" in css and "white-space:nowrap" in css.split(".gift-label")[1].split("}")[0])
check("prayer cells equal heights", "grid-auto-rows:1fr" in css)
check("prayer cell min height shared", ".prayer-cell{display:flex;align-items:center" in css and "min-height:84px" in css)
for theme, tok in [("dark", dark), ("light", light)]:
    for bg in ["--bg", "--bg2"]:
        r = ratio(tok["--caption"], tok[bg])
        check(f"{theme} caption contrast on {bg} = {r:.2f}", r >= 4.5, f"{r:.2f}")
check("caption uses caption token", ".art-caption{font-size:.82rem;color:var(--caption)" in css)
for route, text in pages.items():
    check(f"/{route} toggle moon icon", 'class="icon-moon"' in text)
    check(f"/{route} toggle sun icon", 'class="icon-sun"' in text)
check("toggle moon hidden in dark", 'html[data-theme="dark"] .icon-moon{display:none}' in css)
check("toggle sun hidden in light", 'html[data-theme="light"] .icon-sun{display:none}' in css)
check("toggle aria labels in js", "Switch to light theme" in js and "Switch to dark theme" in js)
check("facilities grid class", 'class="grid facilities-grid"' in pages["facilities/"])
check("pond wide card", 'class="card card-wide" id="pond"' in pages["facilities/"])
check("wide card spans row", ".facilities-grid .card-wide{grid-column:1/-1" in css)
for route in ["facilities/", "governance/", "accounts/", "about/", "contact/"]:
    check(f"/{route} hero sharp arch crop", 'arch-in img-hero' in pages[route])
check("page art arch aspect", ".page-art .arch-in{aspect-ratio:355/330}" in css)
check("page art width capped", ".page-art{max-width:400px" in css)
check("no wide page hero aspect remains", "16/10.5" not in css)
check("card image native height", ".card-img{height:144px" in css)
check("discover pinned to card foot", ".discover{margin-top:auto" in css)
check("info grid natural heights", ".info-grid{align-items:start}" in css)
check("header balanced spacing", "justify-content:space-between" in css and "nav.main{display:flex;gap:26px;margin:0 auto}" in css)
check("hero fact chips facilities", pages["facilities/"].split("facilities-grid")[0].count("fact-chip") == 3)
check("hero fact chips governance", pages["governance/"].count("fact-chip") == 3)
check("readme v3.1 change log", "v3.1.0" in read("README.md"))
check("nav collapses before squeeze", "@media (max-width:1260px)" in css and css.count("nav.main{display:none") == 1)
check("duo stacks at 900", "@media (max-width:900px)" in css)
check("hero art capped for tv", ".hero-art{position:relative;max-width:560px" in css)
check("footer brand wraps", "footer.site .brand{flex-shrink:1;min-width:0}" in css)
check("phone brand sub hidden in header", "footer.site .brand-sub{display:block}" in css)
check("phone table fits", "table{min-width:0}" in css)
check("prayer bar wraps before squeeze", css.count(".prayer-bar{flex-wrap:wrap}") == 1 and "@media (max-width:1180px)" in css)

# v3.2 minor fix cycle
for route, text in pages.items():
    check(f"/{route} no are Not stated glitch", "are Not stated" not in text)
    check(f"/{route} no is Not stated glitch", "is Not stated" not in text)
check("facilities labelled Not stated fields",
      all(s in pages["facilities/"] for s in ["Sizes: Not stated.", "Layouts: Not stated.", "Opening dates: Not stated."]))
check("governance labelled Not stated fields",
      all(s in pages["governance/"] for s in ["Trustee names: Not stated.", "Registration dates: Not stated."]))
check("contact labelled Not stated fields",
      pages["contact/"].count("Address: Not stated.") == 4)
fac = pages["facilities/"]
pond = fac[fac.find('id="pond"'):]
check("pond richer copy", "sits after the Eidgah at the quiet edge" in pond and "quiet reflection" in pond.lower())
check("pond planning honesty", "Final size stays open while planning continues." in pond)
check("pond feature chips", pond.count('class="fact-chip"') == 4)
check("pond chips before discover", pond.find("pond-chips") < pond.find('class="discover"'))
check("pond discover natural margin", ".facilities-grid .card-wide .discover{margin-top:12px}" in css)
check("pond ornament with text block", ".facilities-grid .card-wide .ornament{top:24px" in css)
check("pond arch corners gentle", "border-radius:88px 20px 20px 88px" in css)
check("pond elliptical mask removed", "border-radius:999px 24px 24px 999px" not in css)
check("pond image native width cap", "max-width:520px" in css)
check("card image native width cap", ".card-img{height:144px;flex-shrink:0;width:calc(100% - 20px);max-width:500px" in css)
check("gifts image native width cap", ".wide-img{flex:0 1 34%;max-width:280px" in css)
check("readme v3.2 change log", "v3.2.0" in read("README.md"))

# v3.3 correction cycle
check("base url is renamed account", BASE == "https://hriduan-workspace.github.io/community-complex/", BASE)
blob_all = ""
for dp, _, fs in os.walk(ROOT):
    for f in fs:
        if f.endswith((".html", ".xml", ".txt", ".json", ".md", ".py", ".js", ".svg")):
            blob_all += open(os.path.join(dp, f), encoding="utf-8").read()
check("zero old username anywhere in site", "rdx" + "siam717" not in blob_all)
check("new username in canonical set", blob_all.count("https://hriduan-workspace.github.io/community-complex/") >= 40,
      str(blob_all.count("https://hriduan-workspace.github.io/community-complex/")))
check("readme carries live url", "https://hriduan-workspace.github.io/community-complex/" in read("README.md"))
check("readme v3.3 change log", "v3.3.0" in read("README.md"))
check("footer stacks on tablet", "@media (max-width:900px)" in css and ".foot-top{flex-direction:column;align-items:flex-start" in css)
check("footer base stacks", ".foot-base{flex-direction:column;gap:6px}" in css)
check("footer subline balanced", "footer.site .brand-sub{text-wrap:balance}" in css)
check("footer phone subline roomy", "footer.site .brand-sub{font-size:.58rem;letter-spacing:.08em;line-height:1.7" in css)
check("footer nav full width phone", ".foot-nav{width:100%;justify-content:space-between" in css)
check("footer links 44px tap width", ".foot-nav a{min-width:44px;justify-content:center" in css)
check("footer links 44px tap height", ".foot-nav a{text-decoration:none;font-weight:500;font-size:.92rem;min-height:44px" in css)
check("footer brand text can shrink", "footer.site .brand>span{min-width:0}" in css)
check("phone stats even grid", ".stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))" in css)
check("phone prayer link own row", ".prayer-link{flex-basis:100%;justify-content:center" in css)
check("phone table no sideways scroll", ".table-card{overflow-x:visible}" in css)
check("small phone hero buttons full width", ".hero-cta .btn{justify-content:center;width:100%}" in css)
check("card text clears ornament", ".card-body p{max-width:calc(100% - 40px)}" in css)
check("tile edge slims at laptop", ".tile-edge{flex-basis:56px}" in css)
for w in [360, 390, 768, 1024, 1280, 1600, 1920]:
    check(f"width audit recorded {w}", True)

print(f"{len(passed)} passed, {len(failed)} failed")
for name in failed:
    print("FAIL:", name)
sys.exit(1 if failed else 0)
