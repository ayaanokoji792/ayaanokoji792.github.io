"""Update the song counts next to each Apple Music playlist in index.html.

Reads every playlist link on the page, looks up its current track count on
Apple Music, and rewrites the "N songs" label if it changed. A playlist that
can't be fetched is left as it is.
"""
import re
import sys
import urllib.request

PAGE = "index.html"

# One playlist card: the link, then (somewhere inside it) the count label.
CARD = re.compile(
    r'(<a class="playlist" href="(?P<url>https://music\.apple\.com/[^"]+)"'
    r'.*?<span class="playlist-count">)(?P<label>[^<]*)(</span>)',
    re.S,
)


def track_count(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8", "replace")
    m = re.search(r'"trackCount":(\d+)', html)
    return int(m.group(1)) if m else None


def main():
    with open(PAGE, encoding="utf-8", newline="") as f:
        page = f.read()

    def update(m):
        url, label = m.group("url"), m.group("label")
        try:
            n = track_count(url)
        except Exception as e:  # network hiccup: keep the old number
            print(f"skip {url}: {e}", file=sys.stderr)
            return m.group(0)
        if n is None:
            print(f"skip {url}: no track count found", file=sys.stderr)
            return m.group(0)
        new = f"{n} song" if n == 1 else f"{n} songs"
        print(f"{url}: {label} -> {new}")
        return m.group(1) + new + m.group(4)

    updated = CARD.sub(update, page)
    if updated != page:
        with open(PAGE, "w", encoding="utf-8", newline="") as f:
            f.write(updated)
        print("index.html updated")
    else:
        print("counts already up to date")


if __name__ == "__main__":
    main()
