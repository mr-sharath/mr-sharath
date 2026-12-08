import json
import os
import urllib.request
from collections import Counter

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "mr-sharath")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def render_telemetry_svg(
    repos_count: int,
    commits_1y: int,
    active_days: int,
    peak_day: int,
    peak_date: str,
    stars: int,
    langs: list[tuple[str, int]],
) -> str:
    palette = ["#FCD34D", "#3FB950", "#D97706", "#8B949E"]
    total = sum(c for _, c in langs) or 1
    bar_x, bar_w = 492, 364
    rects, legend = [], []
    cur_x = bar_x
    for i, (name, count) in enumerate(langs[:4]):
        w = max(12, round((count / total) * bar_w)) if i < len(langs[:4]) - 1 else (bar_x + bar_w - cur_x)
        rx = ' rx="4"' if i in (0, len(langs[:4]) - 1) else ""
        rects.append(f'  <rect x="{cur_x}" y="48" width="{w}" height="8"{rx} fill="{palette[i % 4]}"/>')
        lx = 492 + i * 96
        short_name = "Jupyter" if name == "Jupyter Notebook" else name
        legend.append(f'  <text x="{lx}" y="84" font-size="10.5" fill="{palette[i % 4]}">● {short_name} ({count})</text>')
        cur_x += w

    return "\n".join(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="128" viewBox="0 0 880 128" font-family="\'JetBrains Mono\',\'Fira Code\',ui-monospace,Menlo,monospace">',
            '  <rect width="880" height="128" fill="#0A0C10"/>',
            '  <rect x="0.5" y="0.5" width="879" height="127" fill="none" stroke="#30363D"/>',
            f'  <text x="24" y="46" font-family="system-ui,sans-serif" font-size="26" font-weight="900" fill="#FCD34D">{repos_count}</text>',
            '  <text x="24" y="66" font-size="10" fill="#8B949E">REPOS</text>',
            f'  <text x="112" y="46" font-family="system-ui,sans-serif" font-size="26" font-weight="900" fill="#3FB950">{commits_1y}</text>',
            '  <text x="112" y="66" font-size="10" fill="#8B949E">COMMITS (1Y)</text>',
            f'  <text x="220" y="46" font-family="system-ui,sans-serif" font-size="26" font-weight="900" fill="#E6EDF3">{active_days}</text>',
            '  <text x="220" y="66" font-size="10" fill="#8B949E">ACTIVE DAYS</text>',
            f'  <text x="328" y="46" font-family="system-ui,sans-serif" font-size="26" font-weight="900" fill="#F59E0B">{peak_day}</text>',
            '  <text x="328" y="66" font-size="10" fill="#8B949E">PEAK DAY</text>',
            f'  <text x="412" y="46" font-family="system-ui,sans-serif" font-size="26" font-weight="900" fill="#E6EDF3">{stars}</text>',
            '  <text x="412" y="66" font-size="10" fill="#8B949E">STARS</text>',
            '  <text x="492" y="34" font-size="10" font-weight="700" fill="#8B949E" letter-spacing="1.5">LANGUAGE DISTRIBUTION</text>',
            '  <rect x="492" y="48" width="364" height="8" rx="4" fill="#161B22"/>',
            *rects,
            *legend,
            f'  <text x="24" y="108" font-size="10" fill="#6E7681">auto-refreshed every 6h via github actions · peak {peak_date} ({peak_day} commits)</text>',
            "</svg>",
            "",
        ]
    )


def render_skyline_svg(days: list[dict]) -> str:
    days = days[-364:]
    weeks = [days[i : i + 7] for i in range(0, len(days), 7)]
    colors = [
        ("#161B22", "#0D1117", "#21262D"),
        ("#0E4429", "#082C1B", "#166534"),
        ("#006D32", "#004D24", "#26A641"),
        ("#26A641", "#1B7A2F", "#39D353"),
        ("#D97706", "#B45309", "#FCD34D"),
    ]
    towers = []
    ox, oy, dx, dy, sw, sh = 440, 56, 7.2, 3.5, 5.1, 2.55
    for w, week in enumerate(weeks):
        for d, item in enumerate(week):
            lvl = min(4, item.get("level", 0))
            h = 4 + item.get("count", 0) * 3.8
            x = ox + (w - len(weeks) / 2) * dx - (d - 3) * dx
            y = oy + w * dy + d * dy
            left_c, right_c, top_c = colors[lvl]
            top_y = y - h
            towers.append(
                f'<polygon points="{x:.1f},{top_y - sh:.1f} {x + sw:.1f},{top_y:.1f} {x:.1f},{top_y + sh:.1f} {x - sw:.1f},{top_y:.1f}" fill="{top_c}"/>'
            )
            if h > 4.5:
                towers.append(
                    f'<polygon points="{x - sw:.1f},{top_y:.1f} {x:.1f},{top_y + sh:.1f} {x:.1f},{y + sh:.1f} {x - sw:.1f},{y:.1f}" fill="{left_c}"/>'
                )
                towers.append(
                    f'<polygon points="{x + sw:.1f},{top_y:.1f} {x:.1f},{top_y + sh:.1f} {x:.1f},{y + sh:.1f} {x + sw:.1f},{y:.1f}" fill="{right_c}"/>'
                )
    total = sum(d.get("count", 0) for d in days)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="232" viewBox="0 0 880 232" fill="none">\n'
        '  <rect width="880" height="232" fill="#0A0C10"/>\n'
        '  <rect x="0.5" y="0.5" width="879" height="231" fill="none" stroke="#30363D"/>\n'
        '  <g transform="translate(0, 6)">\n    '
        + "\n    ".join(towers)
        + "\n  </g>\n"
        f'  <text x="24" y="216" font-family="ui-monospace,Menlo,monospace" font-size="10" fill="#6E7681">{total} contributions across 52 weeks · amber towers = peak activity</text>\n'
        "</svg>\n"
    )


def main():
    user = fetch_json(f"https://api.github.com/users/{OWNER}")
    repos = fetch_json(f"https://api.github.com/users/{OWNER}/repos?per_page=100")
    contrib = fetch_json(f"https://github-contributions-api.jogruber.de/v4/{OWNER}?y=last")
    days = contrib.get("contributions", [])
    commits_1y = sum(d.get("count", 0) for d in days)
    active_days = sum(1 for d in days if d.get("count", 0) > 0)
    peak = max(days, key=lambda d: d.get("count", 0), default={"count": 0, "date": "N/A"})
    stars = sum(r.get("stargazers_count", 0) for r in repos if isinstance(r, dict))
    langs = Counter(r["language"] for r in repos if isinstance(r, dict) and r.get("language")).most_common(4)

    os.makedirs("assets", exist_ok=True)
    with open("assets/telemetry.svg", "w", encoding="utf-8") as f:
        f.write(
            render_telemetry_svg(
                user.get("public_repos", len(repos)),
                commits_1y,
                active_days,
                peak.get("count", 0),
                peak.get("date", "N/A"),
                stars,
                langs,
            )
        )
    with open("assets/skyline.svg", "w", encoding="utf-8") as f:
        f.write(render_skyline_svg(days))


if __name__ == "__main__":
    main()
