"""One vertical mark per day, in order. Half-height scales with sqrt(count)."""
from datetime import datetime, timedelta, timezone
from math import sqrt
from pathlib import Path
import json
import sys
from string import Template


def render(weeks, today):
    end = today - timedelta(days=(today.weekday() + 1) % 7 + 1)
    start = end - timedelta(days=83)
    by_day = {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}
    counts = [by_day[(start + timedelta(days=i)).isoformat()] for i in range(84)]
    if not all(type(n) is int and n >= 0 for n in counts):
        raise ValueError("Invalid daily contribution count")
    peak = max(counts)
    marker = ""
    if peak:
        index = counts.index(peak)
        x = 191 + index * 7
        day = start + timedelta(days=index)
        side = 1 if index < 60 else -1
        anchor = "start" if side == 1 else "end"
        marker = (
            f'<path d="M{x} 28V12h{side * 10}" stroke="#ff54cc" fill="none"/>'
            f'<circle cx="{x}" cy="28" r="2.6" fill="#ff54cc"/>'
            f'<text x="{x + side * 15}" y="16" text-anchor="{anchor}" '
            f'font-size="12" font-family="monospace" fill="#ff8cd8">'
            f'peak · {day.strftime("%d %b").lower()} / {peak:,}</text>'
        )
    marks = []
    for i, count in enumerate(counts):
        x = 191 + i * 7
        h = round(50 * sqrt(count / peak), 2) if count else 0
        marks.append(f'M{x} {61-h}V{61+h}')
    template = Template(Path(__file__).with_name('header.svg').read_text())
    return template.substitute(
        wave=''.join(marks),
        marker=marker,
        total=f'{sum(counts):,}',
        active=sum(n > 0 for n in counts),
        dates=f'{start:%d %b} – {end:%d %b %Y}'.lower(),
    )


if __name__ == "__main__":
    response = json.load(sys.stdin)
    if response.get("errors"):
        raise ValueError(response["errors"])
    calendar = response["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    print(render(calendar["weeks"], datetime.now(timezone.utc).date()), end="")
