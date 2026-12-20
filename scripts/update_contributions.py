"""Render the profile heatmap from GitHub's public contribution calendar."""

import argparse
import calendar
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import Request, urlopen


CALENDAR_URL = "https://github.com/users/thanay2007/contributions"
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "contributions.svg"
COLORS = ("#342747", "#634697", "#9970da", "#cf91f4", "#ffba9f")
GLYPHS = {
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
}


class ContributionCalendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.tooltips = {}
        self.current_tooltip = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "ContributionCalendar-day" in attrs.get("class", "").split():
            self.cells[attrs["id"]] = (
                date.fromisoformat(attrs["data-date"]),
                int(attrs["data-level"]),
            )
        if tag == "tool-tip":
            self.current_tooltip = attrs.get("for")

    def handle_data(self, data):
        if self.current_tooltip:
            label = self.tooltips.get(self.current_tooltip, "")
            self.tooltips[self.current_tooltip] = label + data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.current_tooltip = None


def parse_days(html):
    parser = ContributionCalendar()
    parser.feed(html)
    days = []
    for cell, (day, level) in parser.cells.items():
        if not 0 <= level < len(COLORS):
            raise ValueError(f"Unexpected contribution level on {day}: {level}")
        label = parser.tooltips.get(cell, "").strip()
        count = re.match(r"([\d,]+) contributions?\b", label)
        if level and count is None:
            raise ValueError(f"Missing contribution count on {day}")
        days.append((day, level, int(count[1].replace(",", "")) if count else 0))

    days.sort()
    if len(days) not in (365, 366) or (days[-1][0] - days[0][0]).days != len(days) - 1:
        raise ValueError("Expected a full rolling year of GitHub contribution days")
    if len({day for day, _, _ in days}) != len(days):
        raise ValueError("GitHub returned duplicate contribution dates")
    return days


def signature_tiles():
    for index, character in enumerate("THANAY"):
        for row, pixels in enumerate(GLYPHS[character]):
            for column, enabled in enumerate(pixels):
                if enabled == "1":
                    x = 530 + (6 * index + column) * 9.4
                    y = 32 + row * 9.4
                    yield f'<rect x="{x:.1f}" y="{y:.1f}" width="7.1" height="7.1" rx="1.6"/>'


def heatmap(days):
    start = days[0][0]
    sunday = start - timedelta(days=(start.weekday() + 1) % 7)
    month_labels = []
    tiles = []
    for day, level, count in days:
        column, row = divmod((day - sunday).days, 7)
        x = 53 + column * 15
        y = 145 + row * 15
        days_left_in_month = calendar.monthrange(day.year, day.month)[1] - day.day
        if day.day == 1 or (day == start and days_left_in_month >= 13):
            if not month_labels or x - month_labels[-1][0] >= 29:
                month_labels.append((x, calendar.month_abbr[day.month]))
        label = f"{day.isoformat()} · {count:,} {'contribution' if count == 1 else 'contributions'}"
        tiles.append(
            f'<rect class="day" x="{x}" y="{y}" width="12" height="12" rx="2.2" '
            f'fill="{COLORS[level]}"><title>{label}</title></rect>'
        )
    labels = (f'<text x="{x}" y="133">{month}</text>' for x, month in month_labels)
    return "\n      ".join(labels), "\n      ".join(tiles)


def render(days):
    start, end = days[0][0], days[-1][0]
    period = f"{start:%b} {start.day}, {start.year} – {end:%b} {end.day}, {end.year}"
    total = sum(count for _, _, count in days)
    active_days = sum(count > 0 for _, _, count in days)
    months, tiles = heatmap(days)
    signature = "\n      ".join(signature_tiles())
    legend = " ".join(
        f'<rect x="{713 + index * 19}" y="268" width="13" height="13" rx="2.2" fill="{color}"/>'
        for index, color in enumerate(COLORS)
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300" role="img" aria-labelledby="title desc">
  <title id="title">{total:,} GitHub contributions by Thanay Bodda</title>
  <desc id="desc">Daily GitHub activity from {period}. The calendar is paired with an illuminated THANAY signature. Brighter tiles represent more contributions.</desc>
  <defs>
    <linearGradient id="surface" x2="1" y2=".9">
      <stop stop-color="#1a122e"/>
      <stop offset="1" stop-color="#291843"/>
    </linearGradient>
    <linearGradient id="tiles" x1="0" x2="1" y1="0" y2=".2">
      <stop stop-color="#a47cf2"/>
      <stop offset=".58" stop-color="#e5a5f8"/>
      <stop offset="1" stop-color="#ffc1a8"/>
    </linearGradient>
    <linearGradient id="glint">
      <stop stop-color="#fff0d9" stop-opacity="0"/>
      <stop offset=".5" stop-color="#fff0d9" stop-opacity=".85"/>
      <stop offset="1" stop-color="#fff0d9" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="signature">
      {signature}
    </clipPath>
  </defs>
  <style>
    .glint {{ opacity: 0; }}
    @media (prefers-reduced-motion: no-preference) {{
      .glint {{ animation: glide 8s linear infinite; }}
    }}
    @keyframes glide {{
      0%, 60% {{ opacity: .85; transform: translateX(-82px); }}
      90%, 100% {{ opacity: .85; transform: translateX(345px); }}
    }}
  </style>
  <rect x=".5" y=".5" width="899" height="299" rx="13" fill="url(#surface)" stroke="#9d81c6" stroke-opacity=".6"/>
  <g font-family="Arial, sans-serif">
    <text x="53" y="66" fill="#fff2f4" font-size="40" font-weight="700">{total:,} contributions</text>
    <text x="54" y="94" fill="#d0bedf" font-size="18">{period}</text>
    <g clip-path="url(#signature)">
      <rect x="528" y="30" width="331" height="64" fill="url(#tiles)"/>
      <rect class="glint" x="530" y="29" width="80" height="68" fill="url(#glint)"/>
    </g>
    <path d="M53 110h796m-796 149h796" stroke="#a98ac9" stroke-opacity=".36"/>
    <g fill="#d9c6e9" font-size="14">
      {months}
      <text x="44" y="170" text-anchor="end">Mon</text>
      <text x="44" y="200" text-anchor="end">Wed</text>
      <text x="44" y="230" text-anchor="end">Fri</text>
    </g>
    <g>
      {tiles}
    </g>
    <g fill="#d9c6e9" font-size="16">
      <text x="53" y="280">{active_days:,} active days</text>
      <text x="702" y="280" text-anchor="end">Less</text>
      {legend}
      <text x="812" y="280">More</text>
    </g>
  </g>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calendar-html", type=Path, help="Render from a saved GitHub calendar")
    args = parser.parse_args()

    if args.calendar_html:
        html = args.calendar_html.read_text(encoding="utf-8")
    else:
        request = Request(CALENDAR_URL, headers={"Accept-Language": "en-US,en;q=0.9"})
        with urlopen(request, timeout=25) as response:
            html = response.read().decode("utf-8")

    days = parse_days(html)
    OUTPUT.write_text(render(days), encoding="utf-8", newline="\n")
    print(f"Rendered {len(days)} days and {sum(count for _, _, count in days):,} contributions.")


if __name__ == "__main__":
    main()
