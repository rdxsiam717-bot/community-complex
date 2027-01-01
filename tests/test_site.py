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
          ["Omor Consortium", "Omor Foundation", "Fawzia Agro"]))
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
check("five gift draw labels", home.count("<span>Gift draw</span>") == 5)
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
check(f"site weight {total} bytes under 900 KB", total < 900_000, str(total))


# v3 concept imagery and typography
imgcss = read("assets/images.css")
check("images.css under 900 KB", len(imgcss.encode()) < 900_000, str(len(imgcss.encode())))
check("eight embedded concept images", imgcss.count("data:image/webp;base64,") == 8,
      str(imgcss.count("data:image/webp;base64,")))
for name in ["hero", "madrasa", "library", "centre", "playground", "eidgah", "pond", "gifts"]:
    check(f"embedded image class img-{name}", f".img-{name}" in imgcss)
for route, text in pages.items():
    check(f"/{route} loads Playfair Display", "Playfair+Display" in text)
    check(f"/{route} loads Inter", "family=Inter" in text)
    check(f"/{route} loads images.css", "assets/images.css" in text)
    check(f"/{route} imagery labelled illustrative", "Illustrative" in text)
check("home hero uses concept crop", 'arch-in img-hero' in home)
check("home six card crops", sum(home.count(f"card-img img-{n}") for n in
      ["madrasa", "library", "centre", "playground", "eidgah", "pond"]) == 6)
check("home gifts crop", "wide-img img-gifts" in home)
check("facilities seven arched cards", pages["facilities/"].count('class="card"') == 7)
check("inner pages carry imagery", all("img-" in pages[r] for r in
      ["facilities/", "governance/", "accounts/", "about/", "contact/"]))
check("no drawn scene svg remains", "<linearGradient" not in allcopy)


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

print(f"{len(passed)} passed, {len(failed)} failed")
for name in failed:
    print("FAIL:", name)
sys.exit(1 if failed else 0)
