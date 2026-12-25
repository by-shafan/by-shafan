"""Render public GitHub metrics without tokens or third-party widget services."""
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

USER = "by-shafan"


def get(url):
    request = Request(url, headers={"User-Agent": "by-shafan-profile"})
    with urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


class Calendar(HTMLParser):
    """Match each calendar cell to its count using GitHub's accessible labels."""

    def __init__(self):
        super().__init__()
        self.cells = {}
        self.counts = {}
        self.target = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "td" and "data-date" in fields:
            self.cells[fields["id"]] = date.fromisoformat(fields["data-date"])
        if tag == "tool-tip":
            self.target = fields.get("for")

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.target = None

    def handle_data(self, data):
        if self.target in self.cells:
            match = re.match(r"(No|[0-9,]+) contributions? on ", data.strip())
            if match:
                value = match[1].replace(",", "")
                self.counts[self.cells[self.target]] = 0 if value == "No" else int(value)


def activity():
    calendar = Calendar()
    calendar.feed(get(f"https://github.com/users/{USER}/contributions"))
    last = max(calendar.counts)
    today = datetime.now(timezone.utc).date()
    if abs((today - last).days) > 1:
        raise ValueError("GitHub returned a stale calendar")
    # Fail on missing days rather than displaying them as zero.
    return [(last - timedelta(days=i), calendar.counts[last - timedelta(days=i)])
            for i in reversed(range(28))]


def repositories():
    projects = {}
    page = 1
    while True:
        url = f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}"
        batch = json.loads(get(url))
        for repo in batch:
            if not repo["private"] and not repo["fork"]:
                projects[repo["id"]] = repo["stargazers_count"]
        if len(batch) < 100:
            return len(projects), sum(projects.values())
        page += 1


def render(days, repos, stars):
    counts = [n for _, n in days]
    total = sum(counts)
    active = sum(n > 0 for n in counts)
    span = f"{days[0][0]:%d %b} – {days[-1][0]:%d %b %Y}"
    chart = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="366" viewBox="0 0 1000 366" role="img" aria-labelledby="title desc">
<title id="title">GitHub activity · {span}</title>
<desc id="desc">{total} contributions on {active} days. {repos} public repositories with {stars} stars, excluding forks.</desc>
<defs>
  <linearGradient id="bg" x2="1" y2=".4"><stop stop-color="#0a1020"/><stop offset="1" stop-color="#1b1d41"/></linearGradient>
  <linearGradient id="bar" x2="0" y2="1"><stop stop-color="#78efdb"/><stop offset="1" stop-color="#8275ef"/></linearGradient>
</defs>
<rect width="1000" height="366" rx="20" fill="url(#bg)"/>
<g font-family="Segoe UI,Arial,sans-serif" fill="#d9defa">
"""]
    metrics = [(total, "Contributions"), (active, "Active days"),
               (repos, "Public repos"), (stars, "Stars received")]
    for i, (number, label) in enumerate(metrics):
        x = 140 + 240*i
        color = "#78efdb" if i == 0 else "#f7f8ff"
        chart.append(f'<g text-anchor="middle"><text x="{x}" y="61" font-size="44" font-weight="700" fill="{color}">{number:,}</text>'
                     f'<text x="{x}" y="92" font-size="21">{label}</text></g>')
        if i:
            chart.append(f'<path d="M{x-120} 32v60" stroke="#3e4165"/>')
    chart.append(f'<path d="M40 119H960" stroke="#3e4165"/>'
                 '<text x="40" y="160" font-size="22" font-weight="600">Daily contributions</text>'
                 f'<text x="960" y="160" text-anchor="end" font-size="21" fill="#b8b5ed">{span}</text>')
    peak = max(1, max(counts))
    for i, (day, n) in enumerate(days):
        x = 41 + 33*i
        h = 102*n/peak
        chart.append(f'<g><title>{day}: {n}</title>')
        if n:
            chart.append(f'<rect x="{x}" y="{300-h:.2f}" width="24" height="{h:.2f}" rx="4" fill="url(#bar)"/>')
            if n == peak:
                chart.append(f'<text x="{x+12}" y="190" font-size="19" text-anchor="middle" fill="#78efdb">{n}</text>')
        else:
            chart.append(f'<path d="M{x+2} 299h20" stroke="#555a80" stroke-width="3" stroke-linecap="round"/>')
        if i in (0, 7, 14, 21, 27):
            anchor = "start" if i == 0 else "end" if i == 27 else "middle"
            pos = 40 if i == 0 else 960 if i == 27 else x+12
            chart.append(f'<text fill="#c2c5e2" x="{pos}" y="339" font-size="20" text-anchor="{anchor}">{day:%d %b}</text>')
        chart.append("</g>")
    chart.append("</g></svg>")
    return chr(10).join(chart) + chr(10)


if __name__ == "__main__":
    svg = render(activity(), *repositories())
    root = ElementTree.fromstring(svg)
    print(root[0].text, root[1].text)
    Path(sys.argv[1]).write_text(svg, encoding="utf-8", newline=chr(10))
