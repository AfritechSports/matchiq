"""Write the pages for MatchIQ's old address (Andrew, 30 Dec 2026: the desks run from the main website).

    python3 tools/old_address.py DIR    then copy DIR onto the `main` branch of Afritech-Advisory/afritech-matchiq

The old address stays up for good, because its links are in posts, emails and PDFs. Every page forwards to the same page
at the new address, in the same language and at the same section, and keeps its title, description and share picture so an
old link still shows its preview. Films, pictures and other files stay where they are. A 3D page where a coach has typed
notes stays open, because the notes are saved in that browser under the old address and can't be moved.
"""
import pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://afritechsports.github.io/matchiq/"
WORKSHOP = ("tools/", "tests/", "i18n/", "build/", "data/", "examples/", "afritech_matchdata", ".github/", ".claude/")
SKIP = ("README.md", "PUBLISHING.md", "pyproject.toml", "sitemap.xml", ".gitignore")
KEEP_META = re.compile(r'<meta[^>]*(?:property="og:|name="(?:twitter:|description|robots))[^>]*>')


def stub(f, h):
    u = SITE + (f[: -len("index.html")] if f.endswith("index.html") else f)
    head = h[: h.index("</head>")]
    t = re.search(r"<title>(.*?)</title>", head, re.S).group(1).strip()
    lang = re.search(r'<html[^>]*lang="([^"]+)"', h).group(1)
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{t}</title>'
            f'<script>location.replace("{u}"+location.search+location.hash)</script>'
            f'<noscript><meta http-equiv="refresh" content="0; url={u}"></noscript>'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="canonical" href="{u}">'
            + "".join(KEEP_META.findall(head)) + f'</head><body><p><a href="{u}">{t}</a></p></body></html>\n')


def keeper(f, h):
    """The full page, which forwards only when no coach's notes are saved in this browser."""
    u = SITE + f
    js = ('<script>try{if(!Object.keys(localStorage).some(function(k){return k.indexOf("pitch-notes:")===0&&localStorage[k].trim()}))'
          f'location.replace("{u}"+location.search+location.hash)}}catch(e){{location.replace("{u}"+location.search+location.hash)}}</script>')
    return re.sub(r"(<head[^>]*>)", lambda m: m[1] + js, h, count=1)


def main(dest):
    dest = pathlib.Path(dest).resolve()
    n = {"pages": 0, "kept open for notes": 0, "files": 0}
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode()
    for f in filter(None, out.split("\0")):
        if f.startswith(WORKSHOP) or f in SKIP or f.startswith("requirements") or (f.startswith("docs/") and f.endswith(".md")):
            continue
        d = dest / f
        d.parent.mkdir(parents=True, exist_ok=True)
        if f.endswith("/3d.html"):
            d.write_text(keeper(f, (ROOT / f).read_text(encoding="utf-8")), encoding="utf-8")
            n["kept open for notes"] += 1
        elif f.endswith(".html") and not f.startswith("google"):
            d.write_text(stub(f, (ROOT / f).read_text(encoding="utf-8")), encoding="utf-8")
            n["pages"] += 1
        else:
            shutil.copyfile(ROOT / f, d)
            n["files"] += 1
    print(n)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
