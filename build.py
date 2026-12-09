import html, pathlib, re, sys

writing = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "../writing")
page = pathlib.Path(__file__).with_name("index.html")


def short(text, limit=160):
    out = ""
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if out and len(out) + len(sentence) > limit:
            break
        out = f"{out} {sentence}".strip()
    return out


def parse(path):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = next(l[2:].strip() for l in lines if l.startswith("# "))
    venue, _, year = next(l[3:].strip() for l in lines if l.startswith("## ")).rpartition(" - ")
    pitch = text.split("## Pitch", 1)[1].split("\n## ", 1)[0].strip() if "## Pitch" in text else ""
    first = next((p for p in re.split(r"\n\s*\n", pitch) if p.strip()), "")
    urls = text.split("## Urls", 1)[1] if "## Urls" in text else ""
    links = re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", urls)
    return {"title": title.rstrip("."), "venue": venue.strip(), "year": year.strip(),
            "pitch": short(" ".join(first.split())), "links": links}


def item(t):
    links = " · ".join(f'<a href="{html.escape(u)}">{html.escape(n.lower())}</a>' for n, u in t["links"])
    pitch = f'<span class="p">{html.escape(t["pitch"])}</span>' if t["pitch"] else ""
    return (f'    <li><span class="yr">{html.escape(t["year"])}</span><span>'
            f'<span class="t">{html.escape(t["title"])}</span>'
            f'<span class="v">{html.escape(t["venue"])}{" · " + links if links else ""}</span>{pitch}</span></li>')


talks = sorted((parse(f) for f in writing.glob("talks/*.md")), key=lambda t: (t["year"], t["title"]), reverse=True)
block = "\n".join(["<!-- talks:start -->", '  <ul class="talks">', *map(item, talks), "  </ul>", "  <!-- talks:end -->"])
src = page.read_text(encoding="utf-8")
page.write_text(re.sub(r"<!-- talks:start -->.*?<!-- talks:end -->", lambda _: block, src, flags=re.S), encoding="utf-8")
print(f"{len(talks)} talks")
