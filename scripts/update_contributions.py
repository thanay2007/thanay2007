"""Render a comet route through a name made from contribution-style tiles."""

import argparse
from datetime import date
from html.parser import HTMLParser
from itertools import accumulate, pairwise
from math import hypot
from pathlib import Path
from urllib.request import Request, urlopen


CALENDAR_URL = "https://github.com/users/thanay2007/contributions"
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "contributions.svg"
NAME = "THANAY"
GLYPHS = {
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
}
PITCH = 20
TILE_SIZE = 15
CROSSING_SECONDS = 8.4
CYCLE_SECONDS = 12


class ContributionCalendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "td" and "ContributionCalendar-day" in attrs.get("class", "").split():
            day = date.fromisoformat(attrs["data-date"])
            self.days[day] = int(attrs["data-level"]) > 0


def parse_calendar(html):
    parser = ContributionCalendar()
    parser.feed(html)
    days = sorted(parser.days.items())
    if len(days) not in (365, 366) or (days[-1][0] - days[0][0]).days != len(days) - 1:
        raise ValueError("Expected a full rolling year of GitHub activity")
    return days


def grid_position(column, row):
    return 13 + column * PITCH, 17 + row * PITCH


def letter_cells(character):
    return [
        (column, row)
        for row, line in enumerate(GLYPHS[character])
        for column, pixel in enumerate(line)
        if pixel == "1"
    ]


def name_curves(days, letters):
    # Use activity only to vary which row the comet visits in each letter.
    # No daily values or time labels are written to the image.
    route = [(-75, 149)]
    preferred_rows = (1, 4, 2, 5, 1, 4)
    for index, cells in enumerate(letters):
        start = len(days) * index // len(letters)
        end = len(days) * (index + 1) // len(letters)
        weekdays = [day.weekday() for day, active in days[start:end] if active]
        drift = round(sum(weekdays) / len(weekdays) - 3) if weekdays else 0
        row_target = min(6, max(0, preferred_rows[index] + drift))
        column, row = min(
            cells,
            key=lambda cell: (abs(cell[1] - row_target), abs(cell[0] - 2)),
        )
        x, y = grid_position(2 + 7 * index + column, 1 + row)
        route.append((x + TILE_SIZE / 2, y + TILE_SIZE / 2))
    route.append((976, 61))

    commands = [f"M{route[0][0]} {route[0][1]}"]
    lengths = []
    for (x1, y1), (x2, y2) in pairwise(route):
        lead = (x2 - x1) * 0.38
        commands.append(f"C{x1 + lead:.2f} {y1} {x2 - lead:.2f} {y2} {x2} {y2}")
        previous = (x1, y1)
        length = 0
        for step in range(1, 17):
            t = step / 16
            s = 1 - t
            x = s**3 * x1 + 3 * s**2 * t * (x1 + lead) + 3 * s * t**2 * (x2 - lead) + t**3 * x2
            y = (s**3 + 3 * s**2 * t) * y1 + (3 * s * t**2 + t**3) * y2
            length += hypot(x - previous[0], y - previous[1])
            previous = (x, y)
        lengths.append(length)

    total_length = sum(lengths)
    arrivals = [distance * CROSSING_SECONDS / total_length for distance in accumulate(lengths[:-1])]
    return " ".join(commands), arrivals


def render(days):
    letters = [letter_cells(character) for character in NAME]
    path, arrivals = name_curves(days, letters)
    loops_at = CROSSING_SECONDS / CYCLE_SECONDS * 100
    masks = []
    illuminated = []
    for index, (cells, arrival) in enumerate(zip(letters, arrivals)):
        tiles = []
        for column, row in cells:
            x, y = grid_position(2 + index * 7 + column, row + 1)
            tiles.append(f'<rect x="{x}" y="{y}" width="{TILE_SIZE}" height="{TILE_SIZE}" rx="3.5"/>')
        masks.append(f'    <g id="letter-{index}">\n      ' + "\n      ".join(tiles) + "\n    </g>")
        illuminated.append(
            f'    <use class="afterglow" href="#letter-{index}" '
            f'style="--arrival:{max(0, arrival - .24):.3f}s"/>'
        )

    letters_markup = "\n".join(masks)
    base = "\n    ".join(f'<use href="#letter-{index}"/>' for index in range(len(letters)))
    glow = "\n".join(illuminated)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="209" viewBox="0 0 900 209" role="img" aria-labelledby="title desc">
  <title id="title">THANAY</title>
  <desc id="desc">A comet leaves glowing tiles in its wake across the name THANAY.</desc>
  <defs>
    <clipPath id="edge">
      <rect x="1" y="1" width="898" height="207" rx="13"/>
    </clipPath>
    <linearGradient id="surface" x2="1" y2=".75">
      <stop stop-color="#18112c"/>
      <stop offset="1" stop-color="#24183b"/>
    </linearGradient>
    <radialGradient id="atmosphere" cx=".63">
      <stop stop-color="#7546af" stop-opacity=".31"/>
      <stop offset="1" stop-color="#7546af" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" x="13" y="17" width="{PITCH}" height="{PITCH}" patternUnits="userSpaceOnUse">
      <rect width="{TILE_SIZE}" height="{TILE_SIZE}" rx="3.5" fill="#aa8bd7" fill-opacity=".15"/>
    </pattern>
    <linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="55" y1="0" x2="849" y2="194">
      <stop stop-color="#9676df"/>
      <stop offset=".53" stop-color="#b783e5"/>
      <stop offset="1" stop-color="#d68fa9"/>
    </linearGradient>
    <linearGradient id="light" gradientUnits="userSpaceOnUse" x1="55" y1="142" x2="849" y2="35">
      <stop stop-color="#c2b0ff"/>
      <stop offset=".46" stop-color="#ffcdf7"/>
      <stop offset="1" stop-color="#ffd1a8"/>
    </linearGradient>
    <linearGradient id="tail" gradientUnits="userSpaceOnUse" x1="-106" y1="0" x2="0" y2="0">
      <stop stop-color="#bc87ff" stop-opacity="0"/>
      <stop offset=".6" stop-color="#d399ff" stop-opacity=".6"/>
      <stop offset="1" stop-color="#ffe0bc"/>
    </linearGradient>
    <radialGradient id="halo">
      <stop stop-color="#ffe2c1" stop-opacity=".78"/>
      <stop offset=".37" stop-color="#f8a9ee" stop-opacity=".36"/>
      <stop offset="1" stop-color="#d98dff" stop-opacity="0"/>
    </radialGradient>
{letters_markup}
  </defs>
  <style>
    .afterglow {{ opacity: .56; }}
    .comet {{
      opacity: 0;
      offset-path: path('{path}');
      offset-rotate: auto;
      offset-anchor: 0 0;
    }}
    @media (prefers-reduced-motion: no-preference) {{
      .afterglow {{ animation: ignite {CYCLE_SECONDS}s linear var(--arrival) infinite both; }}
      .comet {{ animation: cross {CYCLE_SECONDS}s linear infinite; }}
    }}
    @keyframes cross {{
      0% {{ offset-distance: 0%; }}
      {loops_at:.0f}%, 100% {{ offset-distance: 100%; }}
      0%, 72%, 100% {{ opacity: 0; }}
      6%, 64% {{ opacity: 1; }}
    }}
    @keyframes ignite {{
      0% {{ opacity: 0; }}
      4%, 9% {{ opacity: 1; }}
      29% {{ opacity: .57; }}
      57%, 100% {{ opacity: 0; }}
    }}
  </style>
  <g clip-path="url(#edge)">
    <rect width="900" height="209" fill="url(#surface)"/>
    <ellipse cx="585" cy="109" rx="555" ry="180" fill="url(#atmosphere)"/>
    <rect x="13" y="17" width="875" height="175" fill="url(#grid)"/>
    <g fill="url(#ink)">
    {base}
    </g>
    <g fill="url(#light)" stroke="#ffe4ed" stroke-opacity=".38" stroke-width=".55">
{glow}
    </g>
    <path d="{path}" fill="none" stroke="#f4c0ff" stroke-opacity=".17" stroke-width="1.2" stroke-dasharray="1 6" stroke-linecap="round"/>
    <g class="comet">
      <path d="M-109 3Q-70 1-39-5Q-15-9 1 0Q-20 7-45 4Z" fill="url(#tail)"/>
      <path d="M-78 3Q-40-2 0 0" fill="none" stroke="url(#tail)" stroke-width="1.5"/>
      <circle cx="-64" cy="6" r="1.4" fill="#d7acff" opacity=".64"/>
      <circle cx="-38" cy="-7" r="1.9" fill="#f8aff7" opacity=".8"/>
      <circle cx="-23" cy="8" r="1.3" fill="#ffd0d8"/>
      <circle r="32" fill="url(#halo)"/>
      <path d="M-11 0Q-1-1 0-10Q1-1 11 0Q1 1 0 10Q-1 1-11 0Z" fill="#fff6e5"/>
      <circle r="3.1" fill="#fffaf4"/>
    </g>
  </g>
  <rect x=".5" y=".5" width="899" height="208" rx="13" fill="none" stroke="#9d81c6" stroke-opacity=".65"/>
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

    OUTPUT.write_text(render(parse_calendar(html)), encoding="utf-8", newline="\n")
    print("Rendered the name and comet artwork.")


if __name__ == "__main__":
    main()
