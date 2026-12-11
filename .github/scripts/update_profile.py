"""Tự động cập nhật profile README:
  1. svg/lang-stats.svg  - biểu đồ ngôn ngữ động (tự vẽ từ GitHub API, không phụ thuộc dịch vụ ngoài)
  2. README.md           - bảng "Repo cập nhật gần đây" giữa 2 marker RECENT_START / RECENT_END
"""
import html
import json
import os
import math
import re
import textwrap
from datetime import datetime, timedelta, timezone
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import widgets  # noqa: E402
import extras  # noqa: E402
import digest  # noqa: E402

USER = os.environ.get("GH_USER", "dinhhoang0712")
TOKEN = os.environ.get("GITHUB_TOKEN")
ROOT = Path(__file__).resolve().parents[2]

COLORS = {
    "Java": "#b07219", "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "HTML": "#e34c26",
    "CSS": "#563d7c", "Python": "#3572A5", "Shell": "#89e051", "Kotlin": "#A97BFF",
    "Go": "#00ADD8", "PHP": "#4F5D95", "C++": "#f34b7d", "Jupyter Notebook": "#DA5B0B",
    "SCSS": "#c6538c", "Dockerfile": "#384d54",
}
PALETTE = ["#36bcf7", "#bc8cff", "#f778ba", "#7ee787", "#ffa657", "#79c0ff", "#ff7b72", "#d2a8ff"]

# Dự án nổi bật: mô tả + tech tag do mình viết, số sao / ngôn ngữ / ngày cập nhật lấy từ API
FEATURED = {
    "edu-nest": ("SaaS cho trung tâm đào tạo & luyện thi: nhiều trung tâm trên một hệ thống, lớp học, thi, sổ điểm, học phí.",
                 ["Spring Boot", "PostgreSQL RLS", "Multi-tenant"], "#36bcf7"),
    "gate-keep": ("Bán vé & check-in sự kiện. Mỗi vé là mã QR ký số, quét được cả khi mất mạng.",
                  ["Spring Boot", "JWT RS256", "QR ký số"], "#bc8cff"),
    "commerce-forge": ("Hệ thống thương mại điện tử theo kiến trúc Microservices với Spring Boot và Spring Cloud.",
                       ["Microservices", "Spring Cloud", "E-commerce"], "#f778ba"),
    "techradar-vn": ("Phân tích xu hướng công nghệ và thị trường tuyển dụng IT Việt Nam bằng RAG.",
                     ["RAG", "Neo4j", "Qdrant"], "#ffa657"),
    "voice-assistant": ("Trợ lý giọng nói thời gian thực: STT, TTS, nhắc việc, cá nhân hóa và tích hợp LLM.",
                        ["LLM", "Redis", "BullMQ"], "#7ee787"),
    "mongodb_sharding": ("MongoDB Sharded Cluster với Replica Set cho từng shard, theo kiến trúc production.",
                         ["MongoDB", "Sharding", "Replica Set"], "#79c0ff"),
}

# Mô tả tiếng Anh cho phần English
FEATURED_EN = {
    "edu-nest": "Multi-tenant SaaS for training and exam-prep centers: classes, online courses, exams, gradebooks, tuition and notifications.",
    "gate-keep": "Event ticketing and check-in platform with digitally signed QR tickets that can be scanned offline.",
    "commerce-forge": "E-commerce system built as microservices with Spring Boot and Spring Cloud.",
    "techradar-vn": "Tech-trend and IT job-market analytics for Vietnam, powered by RAG over a knowledge graph.",
    "voice-assistant": "Real-time voice assistant: speech-to-text, text-to-speech, reminders, personalization and LLM integration.",
    "mongodb_sharding": "Production-style MongoDB sharded cluster with a replica set per shard.",
}


def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-updater", "Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch_repos():
    repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=updated")
    return [r for r in repos if not r["fork"] and r["name"].lower() != USER.lower()]


def language_totals(repos):
    total = Counter()
    for r in repos:
        try:
            total.update(api(r["languages_url"]))
        except Exception as e:  # một repo lỗi không làm hỏng cả script
            print("skip languages for", r["name"], e)
    return total


def build_lang_svg(total):
    total = Counter({k: v for k, v in total.items() if k not in IGNORE_LANGS})
    top = total.most_common(7)
    s = sum(total.values()) or 1
    W, ROW, PAD = 560, 34, 56
    H = PAD + ROW * len(top) + 20
    bar_w = 300
    rows = []
    for i, (lang, n) in enumerate(top):
        pct = n / s * 100
        color = COLORS.get(lang, PALETTE[i % len(PALETTE)])
        y = PAD + i * ROW
        fill = max(3, bar_w * pct / 100 * (100 / max(top[0][1] / s * 100, 1)) * 0.98)
        rows.append(
            f'<g transform="translate(24,{y})">'
            f'<circle cx="6" cy="10" r="6" fill="{color}"/>'
            f'<text x="20" y="15" fill="#e6edf3" font-size="14" font-weight="600">{html.escape(lang)}</text>'
            f'<rect x="170" y="3" width="{bar_w}" height="14" rx="7" fill="#21262d"/>'
            f'<rect x="170" y="3" width="0" height="14" rx="7" fill="{color}">'
            f'<animate attributeName="width" from="0" to="{fill:.1f}" dur="1.1s" begin="{0.15*i:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/></rect>'
            f'<text x="{170+bar_w+14}" y="15" fill="#8b949e" font-size="13">{pct:.1f}%</text></g>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W+70}" height="{H}" viewBox="0 0 {W+70} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<rect x="1" y="1" width="{W+68}" height="{H-2}" rx="14" fill="#0d1117" stroke="#30363d"/>
<text x="24" y="34" fill="#36bcf7" font-size="17" font-weight="700">Ngôn ngữ mình dùng nhiều nhất</text>
<text x="{W+46}" y="34" fill="#8b949e" font-size="12" text-anchor="end">theo dung lượng code · {len(total)} ngôn ngữ</text>
{''.join(rows)}
</svg>'''


def build_project_card(repo, desc, tags, accent):
    W, H = 480, 212
    lang = repo.get("language") or "—"
    lc = COLORS.get(lang, accent)
    live = ""
    if (repo.get("homepage") or "").strip():
        lx = 54 + len(repo["name"]) * 10.6 + 14
        live = (f'<g transform="translate({lx:.1f},28)"><rect width="58" height="22" rx="11" fill="#238636" fill-opacity=".2" stroke="#3fb950"/>'
                f'<circle cx="14" cy="11" r="4" fill="#3fb950"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
                f'<text x="24" y="15.5" fill="#3fb950" font-size="11" font-weight="800">LIVE</text></g>')
    lines = textwrap.wrap(desc, 60)[:3]
    text = "".join(f'<text x="28" y="{86+i*21}" fill="#9da7b3" font-size="13.5">{html.escape(l)}</text>' for i, l in enumerate(lines))
    chips, x = [], 28
    for t in tags:
        w = len(t) * 7.4 + 24
        chips.append(f'<g transform="translate({x:.1f},140)"><rect width="{w:.1f}" height="26" rx="13" fill="{accent}" fill-opacity=".13" stroke="{accent}" stroke-opacity=".6"/>'
                     f'<text x="{w/2:.1f}" y="17.5" text-anchor="middle" fill="#e6edf3" font-size="12" font-weight="600">{html.escape(t)}</text></g>')
        x += w + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#161b22"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16"/></clipPath>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="url(#bg)" stroke="#30363d"/>
<g clip-path="url(#c)">
<rect x="0" y="0" width="{W}" height="4" fill="{accent}"/>
<rect x="-160" y="0" width="160" height="{H}" fill="url(#sh)"><animate attributeName="x" values="-160;{W}" dur="5s" repeatCount="indefinite"/></rect>
</g>
<g transform="translate(28,30)" fill="{accent}"><path d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.5 2.5 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.5 2.5 0 0 1 4.5 9h8Z" transform="scale(1.15)"/></g>
<text x="54" y="44" fill="#f0f6fc" font-size="19" font-weight="700">{html.escape(repo["name"])}</text>{live}
{text}
{"".join(chips)}
<line x1="28" y1="178" x2="{W-28}" y2="178" stroke="#21262d"/>
<g font-size="12.5" fill="#8b949e">
<circle cx="34" cy="195" r="5" fill="{lc}"/><text x="46" y="199.5">{html.escape(lang)}</text>
<text x="{W//2-10}" y="199.5">★ {repo["stargazers_count"]}</text>
<text x="{W-28}" y="199.5" text-anchor="end">Cập nhật {repo["pushed_at"][:10]}</text>
</g>
</svg>'''


def fetch_events():
    events = []
    for page in (1, 2, 3):
        try:
            chunk = api(f"https://api.github.com/users/{USER}/events/public?per_page=100&page={page}")
        except Exception as e:
            print("events page", page, "failed:", e)
            break
        if not chunk:
            break
        events += chunk
    return events


def daily_activity(events, days=30):
    today = datetime.now(timezone.utc).date()
    counts = {today - timedelta(days=i): 0 for i in range(days - 1, -1, -1)}
    for ev in events:
        d = datetime.fromisoformat(ev["created_at"].replace("Z", "+00:00")).date()
        if d in counts:
            counts[d] += (ev.get("payload", {}).get("size") or 1) if ev["type"] == "PushEvent" else 1
    return list(counts.items())


def build_activity_svg(series):
    W, H = 900, 280
    L, R, T, B = 56, 30, 70, 44
    pw, ph = W - L - R, H - T - B
    vals = [v for _, v in series]
    top = max(max(vals), 4)
    top = ((top + 3) // 4) * 4
    n = len(series)
    pts = [(L + i * pw / (n - 1), T + ph - v / top * ph) for i, (_, v) in enumerate(series)]
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = line + f" L{pts[-1][0]:.1f},{T+ph} L{pts[0][0]:.1f},{T+ph} Z"
    grid = "".join(
        f'<line x1="{L}" y1="{T+ph-ph*k/4:.1f}" x2="{W-R}" y2="{T+ph-ph*k/4:.1f}" stroke="#21262d"/>'
        f'<text x="{L-12}" y="{T+ph-ph*k/4+4:.1f}" text-anchor="end" fill="#8b949e" font-size="11">{top*k//4}</text>' for k in range(5))
    xl = "".join(f'<text x="{pts[i][0]:.1f}" y="{H-16}" text-anchor="middle" fill="#8b949e" font-size="11">{series[i][0].strftime("%d/%m")}</text>' for i in range(0, n, 5))
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4 if v else 2.2}" fill="{"#36bcf7" if v else "#30363d"}" opacity="0">'
        f'<set attributeName="opacity" to="1" begin="{1.2+i*0.03:.2f}s" fill="freeze"/><title>{d.strftime("%d/%m/%Y")}: {v}</title></circle>'
        for i, ((x, y), (d, v)) in enumerate(zip(pts, series)))
    total = sum(vals)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs>
<linearGradient id="af" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#36bcf7" stop-opacity=".45"/><stop offset="1" stop-color="#bc8cff" stop-opacity="0"/></linearGradient>
<linearGradient id="al" x1="0" x2="1"><stop offset="0" stop-color="#36bcf7"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="#0d1117" stroke="#30363d"/>
<text x="28" y="38" fill="#f0f6fc" font-size="18" font-weight="700">Hoạt động 30 ngày gần đây</text>
<text x="28" y="58" fill="#8b949e" font-size="13">{total} đóng góp công khai · commit, PR, issue, review</text>
{grid}
<path d="{area}" fill="url(#af)" opacity="0"><animate attributeName="opacity" from="0" to="1" dur="1.4s" begin=".5s" fill="freeze"/></path>
<path d="{line}" fill="none" stroke="url(#al)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">
<animate attributeName="stroke-dashoffset" from="1" to="0" dur="1.8s" fill="freeze" calcMode="spline" keySplines=".4 0 .2 1" keyTimes="0;1"/></path>
{dots}{xl}
</svg>'''


def build_badges_svg(user, repos, totals, recent):
    since = datetime.fromisoformat(user["created_at"].replace("Z", "+00:00"))
    years = max(1, round((datetime.now(timezone.utc) - since).days / 365))
    stars = sum(r["stargazers_count"] for r in repos)
    items = [
        ("Repo công khai", user["public_repos"], "#36bcf7"),
        ("Ngôn ngữ", len(totals), "#bc8cff"),
        ("Sao nhận được", stars, "#e3b341"),
        ("Người theo dõi", user["followers"], "#f778ba"),
        ("Đóng góp 30 ngày", recent, "#7ee787"),
        ("Năm trên GitHub", years, "#ffa657"),
    ]
    W, H, cw = 900, 190, 150
    out = []
    for i, (label, val, c) in enumerate(items):
        cx = cw * i + cw / 2
        out.append(
            f'<g opacity="0"><set attributeName="opacity" to="1" begin="{i*0.15:.2f}s" fill="freeze"/>'
            f'<circle cx="{cx}" cy="82" r="50" fill="{c}" fill-opacity=".07"/>'
            f'<circle cx="{cx}" cy="82" r="46" fill="#0d1117" stroke="{c}" stroke-opacity=".35" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="82" r="46" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-dasharray="60 230">'
            f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} 82" to="360 {cx} 82" dur="{5+i}s" repeatCount="indefinite"/></circle>'
            f'<text x="{cx}" y="92" text-anchor="middle" fill="#f0f6fc" font-size="30" font-weight="800">{val}</text>'
            f'<text x="{cx}" y="158" text-anchor="middle" fill="{c}" font-size="13" font-weight="700">{html.escape(label)}</text></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">'
            + "".join(out) + "</svg>")


def rel_time(iso):
    d = (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    if d <= 0:
        return "hôm nay"
    if d < 7:
        return f"{d} ngày trước"
    if d < 30:
        return f"{d // 7} tuần trước"
    if d < 365:
        return f"{d // 30} tháng trước"
    return f"{d // 365} năm trước"


def short_desc(repo, limit=92):
    desc = (FEATURED[repo["name"]][0] if repo["name"] in FEATURED else (repo["description"] or "Chưa có mô tả")).replace("\n", " ")
    if len(desc) > limit:
        desc = desc[: limit - 1].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
    return desc


# ---------------------------------------------------------------- contribution calendar
def fetch_calendar_html():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                                 headers={"User-Agent": "Mozilla/5.0 (profile-readme-updater)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def _raw_days(page):
    """[(ngày, level, số đóng góp)] theo đúng lịch contribution công khai."""
    counts = {}
    for cid, txt in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*([^<]*?)\s*</tool-tip>', page):
        m = re.match(r"(\d+) contribution", txt)
        counts[cid] = int(m.group(1)) if m else 0
    days = []
    for date, cid, level in re.findall(r'data-date="([\d-]+)" id="([^"]+)" data-level="(\d)"', page):
        days.append((datetime.strptime(date, "%Y-%m-%d").date(), int(level), counts.get(cid, 0)))
    if not days:
        raise ValueError("không đọc được lịch contribution")
    return sorted(days)


def parse_calendar(page):
    """Trả về (cells, total) với cells = [(col, row, level, count)], col = tuần, row = thứ (0 = Chủ nhật)."""
    days = _raw_days(page)
    start = days[0][0] - timedelta(days=(days[0][0].weekday() + 1) % 7)  # lùi về Chủ nhật
    cells = [((d - start).days // 7, (d.weekday() + 1) % 7, lv, c) for d, lv, c in days]
    return sorted(cells), sum(c for _, _, _, c in cells)


def streaks(page):
    """(chuỗi hiện tại, khoảng, chuỗi dài nhất, khoảng, số ngày có đóng góp)."""
    days = _raw_days(page)
    fmt = lambda a, b: f"{a:%d/%m} – {b:%d/%m}" if a != b else f"{a:%d/%m}"
    runs, cur = [], []
    for d, _, c in days:
        if c > 0 and (not cur or (d - cur[-1]).days == 1):
            cur.append(d)
        elif c > 0:
            runs.append(cur)
            cur = [d]
        else:
            if cur:
                runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    longest = max(runs, key=len, default=[])
    last_day = days[-1][0]
    current = runs[-1] if runs and (last_day - runs[-1][-1]).days <= 1 else []
    return (len(current), fmt(current[0], current[-1]) if current else "",
            len(longest), fmt(longest[0], longest[-1]) if longest else "",
            sum(1 for _, _, c in days if c > 0))


def build_snake_svg(cells, total):
    pitch, size, pad_x, pad_top = 15, 12, 28, 62
    cols = max(c for c, _, _, _ in cells) + 1
    W, H = pad_x * 2 + cols * pitch, pad_top + 7 * pitch + 30
    empty = "#161b22"
    palette = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
    order = [(c, (r if c % 2 == 0 else 6 - r)) for c in range(cols) for r in range(7)]  # đi zigzag từng cột
    pos = {rc: i for i, rc in enumerate(order)}
    by = {(c, r): (lv, n) for c, r, lv, n in cells}
    n_steps = len(order)
    step = 0.09
    T = n_steps * step
    center = lambda c, r: (pad_x + c * pitch + size / 2, pad_top + r * pitch + size / 2)
    path = "M" + " L".join("%.1f,%.1f" % center(c, r) for c, r in order)
    rects = []
    for c in range(cols):
        for r in range(7):
            lv = by.get((c, r), (0, 0))[0]
            x, y = pad_x + c * pitch, pad_top + r * pitch
            if lv == 0:
                rects.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="3" fill="{empty}"/>')
            else:
                p_ = pos[(c, r)] / max(n_steps - 1, 1)
                rects.append(
                    f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="3" fill="{palette[lv]}">'
                    f'<animate attributeName="fill" dur="{T:.1f}s" repeatCount="indefinite" calcMode="discrete" '
                    f'keyTimes="0;{p_:.4f}" values="{palette[lv]};{empty}"/></rect>')
    seg_cols = ["#d2a8ff", "#bc8cff", "#a371f7", "#8957e5", "#6e40c9", "#5a32a3"]
    segs = []
    for k, col in enumerate(seg_cols):
        sz = size + 2 - k * 0.6
        segs.append(
            f'<rect x="{-sz/2:.1f}" y="{-sz/2:.1f}" width="{sz:.1f}" height="{sz:.1f}" rx="4" fill="{col}" visibility="hidden">'
            f'<set attributeName="visibility" to="visible" begin="{k*step:.2f}s"/>'
            f'<animateMotion path="{path}" dur="{T:.1f}s" begin="{k*step:.2f}s" repeatCount="indefinite" calcMode="linear"/></rect>')
    hx, hy = center(*order[0])
    eyes = (f'<g visibility="hidden"><set attributeName="visibility" to="visible" begin="0s"/>'
            f'<animateMotion path="{path}" dur="{T:.1f}s" repeatCount="indefinite" calcMode="linear"/>'
            f'<circle cx="2.2" cy="-2" r="1.6" fill="#0d1117"/><circle cx="2.2" cy="2" r="1.6" fill="#0d1117"/></g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="#0d1117" stroke="#30363d"/>
<text x="{pad_x}" y="32" fill="#f0f6fc" font-size="17" font-weight="700">{total} đóng góp trong năm qua</text>
<text x="{pad_x}" y="50" fill="#8b949e" font-size="12.5">Con rắn ăn dần các ô hoạt động · dữ liệu lịch contribution công khai</text>
{''.join(rects)}
{''.join(reversed(segs))}{eyes}
</svg>"""


def build_3d_svg(cells, total):
    u, a, ox, rp = 15.0, 12.0, 7.0, 10.0      # độ rộng tuần, độ rộng cột, lệch chiều sâu, độ cao hàng
    hmax = [2, 20, 36, 54, 74]
    tops = ["#222b3a", "#3d8bff", "#a371f7", "#e2c5ff", "#ff8ac2"]
    fronts = ["#161c27", "#1f6feb", "#8957e5", "#b490d9", "#e0589b"]
    sides = ["#1a2230", "#154fb0", "#6a3fc0", "#8f6fb5", "#b8427f"]
    cols = max(c for c, _, _, _ in cells) + 1
    pad_x, pad_top = 34, 92
    W = int(pad_x * 2 + cols * u + 6 * ox + 10)
    maxh = hmax[-1]
    H = int(pad_top + maxh + 7 * rp + 36)
    maxc = max((n for _, _, _, n in cells), default=1) or 1
    out = []
    fmt = lambda pts: " ".join("%.1f,%.1f" % q for q in pts)
    for c, r, lv, n in sorted(cells, key=lambda t: (t[1], t[0])):   # hàng xa trước, gần sau
        fx = pad_x + c * u + (6 - r) * ox
        fy = pad_top + maxh + r * rp
        h = hmax[0] if lv == 0 else 8 + (hmax[lv] - 8) * (0.6 + 0.4 * min(1, n / maxc))
        bx, by = ox * 0.85, -rp * 0.85
        g = (f'<polygon points="{fmt([(fx + a, fy), (fx + a + bx, fy + by), (fx + a + bx, fy + by - h), (fx + a, fy - h)])}" fill="{sides[lv]}"/>'
             f'<polygon points="{fmt([(fx, fy), (fx + a, fy), (fx + a, fy - h), (fx, fy - h)])}" fill="{fronts[lv]}"/>'
             f'<polygon points="{fmt([(fx, fy - h), (fx + a, fy - h), (fx + a + bx, fy - h + by), (fx + bx, fy - h + by)])}" fill="{tops[lv]}"/>')
        if lv == 0:
            out.append(g)
        else:
            out.append(
                f'<g transform="translate({fx:.1f},{fy:.1f})"><g><animateTransform attributeName="transform" type="scale" '
                f'from="1 0.02" to="1 1" dur="0.8s" begin="{0.4 + c * 0.035:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .9 .3 1" keyTimes="0;1"/>'
                f'<g transform="translate({-fx:.1f},{-fy:.1f})">{g}</g></g><title>{n} đóng góp</title></g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs><radialGradient id="g3" cx=".5" cy="1" r=".8"><stop offset="0" stop-color="#bc8cff" stop-opacity=".16"/><stop offset="1" stop-color="#bc8cff" stop-opacity="0"/></radialGradient></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="#0d1117" stroke="#30363d"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="url(#g3)"/>
<text x="28" y="36" fill="#f0f6fc" font-size="18" font-weight="700">{total} đóng góp trong năm qua</text>
<text x="28" y="56" fill="#8b949e" font-size="12.5">Mỗi cột là một ngày · càng cao, càng nhiều đóng góp · rê chuột để xem số liệu</text>
{''.join(out)}
</svg>"""


def build_recent_row(repo, idx):
    W, H = 860, 76
    accent = FEATURED[repo["name"]][2] if repo["name"] in FEATURED else PALETTE[idx % len(PALETTE)]
    lang = repo.get("language") or "—"
    lc = COLORS.get(lang, accent)
    lw = len(lang) * 7.2 + 30
    fresh = idx == 0
    pulse = (f'<circle cx="34" cy="{H/2}" r="6" fill="none" stroke="{accent}"><animate attributeName="r" values="6;17" dur="1.8s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values=".9;0" dur="1.8s" repeatCount="indefinite"/></circle>') if fresh else ""
    badge = (f'<g transform="translate({28+len(repo["name"])*10.4+34:.1f},19)"><rect width="46" height="20" rx="10" fill="{accent}" fill-opacity=".2" stroke="{accent}"/>'
             f'<text x="23" y="14" text-anchor="middle" fill="{accent}" font-size="11" font-weight="800">MỚI</text></g>') if fresh else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs><linearGradient id="r" x1="0" x2="1"><stop offset="0" stop-color="{accent}" stop-opacity=".14"/><stop offset=".55" stop-color="#0d1117" stop-opacity="0"/></linearGradient>
<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14"/></clipPath></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#30363d"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="url(#r)"/>
<g clip-path="url(#c)"><rect x="1" y="1" width="5" height="{H-2}" fill="{accent}"/><rect x="-200" y="0" width="200" height="{H}" fill="url(#sh)"><animate attributeName="x" values="-200;{W}" dur="6s" begin="{idx*0.8}s" repeatCount="indefinite"/></rect></g>
{pulse}<circle cx="34" cy="{H/2}" r="6" fill="{accent}"/>
<text x="58" y="31" fill="#f0f6fc" font-size="18" font-weight="700">{html.escape(repo["name"])}</text>{badge}
<text x="58" y="55" fill="#8b949e" font-size="13.5">{html.escape(short_desc(repo))}</text>
<g transform="translate({W-28-lw:.1f},14)"><rect width="{lw:.1f}" height="24" rx="12" fill="{lc}" fill-opacity=".14" stroke="{lc}" stroke-opacity=".6"/>
<circle cx="14" cy="12" r="4" fill="{lc}"/><text x="24" y="16.5" fill="#e6edf3" font-size="12" font-weight="600">{html.escape(lang)}</text></g>
<text x="{W-28}" y="62" text-anchor="end" fill="#8b949e" font-size="12.5">★ {repo["stargazers_count"]}  ·  {rel_time(repo["pushed_at"])}</text>
</svg>'''


def build_recent_block(repos, root=None):
    out = []
    top = sorted(repos, key=lambda x: x["pushed_at"], reverse=True)[:5]
    for i, r in enumerate(top):
        if root is not None:
            (root / f"row-{i}.svg").write_text(build_recent_row(r, i), encoding="utf-8")
        out.append(f'<a href="{r["html_url"]}"><img src="svg/recent/row-{i}.svg" width="100%" alt="{r["name"]}"/></a>')
    return "\n".join(out)


# ---------------------------------------------------------------- phát hiện công nghệ từ code
MINOR_TECH = {"Docker", "GitHub Actions", "OAuth2", "Flyway", "Vite", "JWT", "MinIO", "Nginx", "Jenkins"}
IGNORE_LANGS = {"Jupyter Notebook", "Dockerfile", "PLpgSQL", "Makefile"}
HANDLE = os.environ.get("PROFILE_HANDLE", "hoangvd")
HERO_NAME = os.environ.get("PROFILE_NAME", "Vũ Đình Hoàng")

JAVA_RULES = [("spring-boot", "Spring Boot"), ("spring-cloud", "Spring Cloud"), ("postgresql", "PostgreSQL"), ("mysql", "MySQL"),
              ("mongodb", "MongoDB"), ("redis", "Redis"), ("kafka", "Kafka"), ("jjwt", "JWT"), ("websocket", "WebSocket"),
              ("neo4j", "Neo4j"), ("elasticsearch", "Elasticsearch"), ("rabbitmq", "RabbitMQ"), ("flyway", "Flyway"),
              ("keycloak", "Keycloak"), ("oauth2", "OAuth2"), ("qdrant", "Qdrant"), ("minio", "MinIO")]
NODE_RULES = [('"react"', "React"), ('"next"', "Next.js"), ("@nestjs/core", "NestJS"), ("tailwindcss", "TailwindCSS"),
              ('"typescript"', "TypeScript"), ('"express"', "Express"), ("socket.io", "Socket.io"), ("bullmq", "BullMQ"),
              ("mongoose", "MongoDB"), ("ioredis", "Redis"), ("prisma", "Prisma"), ("typeorm", "TypeORM"), ('"vite"', "Vite"),
              ('"sass"', "SASS"), ("jsonwebtoken", "JWT"), ("@qdrant", "Qdrant"), ('"pg"', "PostgreSQL"), ("mysql2", "MySQL")]
PY_RULES = [("fastapi", "FastAPI"), ("flask", "Flask"), ("django", "Django"), ("scikit-learn", "scikit-learn"),
            ("tensorflow", "TensorFlow"), ("torch", "PyTorch"), ("qdrant", "Qdrant"), ("neo4j", "Neo4j")]
MANIFEST_RULES = {"pom.xml": JAVA_RULES, "build.gradle": JAVA_RULES, "build.gradle.kts": JAVA_RULES,
                  "package.json": NODE_RULES, "requirements.txt": PY_RULES, "pyproject.toml": PY_RULES}
NODE_MARKERS = ("@nestjs/core", '"express"', "socket.io", "bullmq")
FILE_RULES = {"dockerfile": "Docker", "docker-compose.yml": "Docker", "docker-compose.yaml": "Docker", "jenkinsfile": "Jenkins",
              "go.mod": "Go", "composer.json": "Laravel", "nginx.conf": "Nginx"}

def raw_text(repo, path):
    url = f"https://raw.githubusercontent.com/{USER}/{repo['name']}/{repo['default_branch']}/{urllib.parse.quote(path)}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "profile-readme-updater"}), timeout=20) as r:
            return r.read(400_000).decode("utf-8", "ignore").lower()
    except Exception:
        return ""


def detect_stack(repo):
    """Đọc cây thư mục + các file manifest để biết repo dùng công nghệ gì."""
    found = set()
    try:
        tree = api(f"https://api.github.com/repos/{USER}/{repo['name']}/git/trees/{repo['default_branch']}?recursive=1")["tree"]
    except Exception as e:
        print("skip tree", repo["name"], e)
        return found
    manifests = []
    for t in tree:
        path = t["path"]
        base = path.rsplit("/", 1)[-1].lower()
        if base in FILE_RULES:
            found.add(FILE_RULES[base])
        if path.startswith(".github/workflows/"):
            found.add("GitHub Actions")
        if base == "claude.md" or path.startswith(".claude/"):
            found.add("AI:Claude Code")
        elif path.startswith(".cursor/") or base == ".cursorrules":
            found.add("AI:Cursor")
        elif base == "copilot-instructions.md":
            found.add("AI:GitHub Copilot")
        elif base == "agents.md":
            found.add("AI:AI agents")
        elif base == "gemini.md":
            found.add("AI:Gemini")
        if base in MANIFEST_RULES and path.count("/") <= 2 and "node_modules" not in path:
            manifests.append((path, base))
    for path, base in manifests[:6]:
        txt = raw_text(repo, path)
        for needle, name in MANIFEST_RULES[base]:
            if needle in txt:
                found.add(name)
        if base == "package.json" and any(m in txt for m in NODE_MARKERS):
            found.add("Node.js")
    return found


CATEGORIES = [
    ("Frontend", "#f778ba", {"React", "Next.js", "Vite", "TailwindCSS", "SASS", "TypeScript", "JavaScript", "HTML", "CSS", "SCSS"}),
    ("Backend", "#bc8cff", {"Java", "Go", "Kotlin", "PHP", "C++", "Spring Boot", "Spring Cloud", "NestJS", "Node.js", "Express", "Laravel",
                            "JWT", "OAuth2", "WebSocket", "Socket.io", "Kafka", "RabbitMQ", "BullMQ", "Prisma", "TypeORM"}),
    ("Database", "#ffa657", {"PostgreSQL", "MySQL", "MongoDB", "Redis", "Flyway", "Elasticsearch", "MinIO"}),
    ("DevOps", "#7ee787", {"Docker", "GitHub Actions", "Jenkins", "Nginx", "Shell", "Kubernetes"}),
    ("AI & Data", "#36bcf7", {"RAG", "Qdrant", "Neo4j", "Python", "Jupyter Notebook", "PyTorch", "TensorFlow", "scikit-learn", "FastAPI", "Flask", "Django"}),
]


def skill_details(repos, techs_by_repo):
    used = {}
    for r in repos:
        names = {t for t in techs_by_repo.get(r["name"], set()) if not t.startswith("AI:")}
        if r.get("language"):
            names.add(r["language"])
        for n in names:
            used[n] = used.get(n, 0) + 1
    rows = []
    for label, color, members in CATEGORIES:
        hits = sorted(((n, c) for n, c in used.items() if n in members), key=lambda x: -x[1])
        raw = sum(math.log1p(c) for _, c in hits)
        rows.append((label, raw, color, [n for n, _ in hits]))
    top = max((r[1] for r in rows), default=0) or 1
    return [(l, round(max(0.12, raw / top), 2), c, t) for l, raw, c, t in rows]


def ai_badges(repos, techs_by_repo):
    tools = Counter(t[3:] for ts in techs_by_repo.values() for t in ts if t.startswith("AI:"))
    badges = ["[![Claude Code](https://img.shields.io/badge/Claude%20Code-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.com/claude-code)"]
    extra = {"Cursor": "Cursor-000000", "GitHub Copilot": "GitHub%20Copilot-1f6feb", "Gemini": "Gemini-8E75B2", "AI agents": "AGENTS.md-444444"}
    for t in tools:
        if t in extra:
            badges.append(f"![{t}](https://img.shields.io/badge/{extra[t]}?style=for-the-badge)")
    note = ""
    n = sum(1 for ts in techs_by_repo.values() if any(x.startswith("AI:") for x in ts))
    if n:
        note = f"\n\n<sub>🔎 Tự phát hiện: **{n}/{len(repos)}** repo có dấu vết làm việc cùng AI (như `CLAUDE.md`, `.claude/`).</sub>"
    return " ".join(badges) + note


def replace_block(text, name, content):
    pat = rf"<!--{name}_START-->.*?<!--{name}_END-->"
    block = f"<!--{name}_START-->\n{content}\n<!--{name}_END-->"
    return re.sub(pat, lambda _: block, text, flags=re.S)


def pick_featured(repos, techs_by_repo, limit=6):
    by = {r["name"]: r for r in repos}
    names = [n for n in FEATURED if n in by]
    for r in sorted(repos, key=lambda x: x["pushed_at"], reverse=True):
        if len(names) >= limit:
            break
        if r["name"] not in names:
            names.append(r["name"])
    out = []
    for i, n in enumerate(names[:limit]):
        r = by[n]
        if n in FEATURED:
            desc, tags, accent = FEATURED[n]
        else:
            desc = short_desc(r, 110)
            tags = sorted(t for t in techs_by_repo.get(n, []) if not t.startswith("AI:"))[:3] or [r.get("language") or "Code"]
            accent = PALETTE[i % len(PALETTE)]
        out.append((r, desc, tags, accent))
    return out


TAG_EN = {"QR ký số": "Signed QR"}


def build_en_projects(picked):
    out = []
    for r, desc, tags, accent in picked:
        text = FEATURED_EN.get(r["name"]) or (r.get("description") or "").strip() or desc
        en_tags = [TAG_EN.get(t, t) for t in tags]
        out.append(f"- [**{r['name']}**]({r['html_url']}) — {text} <br/>`{'` `'.join(en_tags)}`")
    return "\n".join(out)


def build_more_table(rest, techs_by_repo):
    rows = ["| Dự án | Mô tả | Công nghệ |", "|:---|:---|:---|"]
    for r in sorted(rest, key=lambda x: x["pushed_at"], reverse=True):
        tech = " · ".join(sorted(t for t in techs_by_repo.get(r["name"], []) if not t.startswith("AI:"))[:4]) or (r.get("language") or "—")
        rows.append(f"| [{r['name']}]({r['html_url']}) | {short_desc(r, 80).replace('|', '/')} | {tech} |")
    return "\n".join(rows)


def main():
    svg = ROOT / "svg"
    repos = fetch_repos()
    totals = language_totals(repos)
    (svg / "lang-stats.svg").write_text(build_lang_svg(totals), encoding="utf-8")
    langs = [l for l, _ in totals.most_common() if l not in IGNORE_LANGS]

    # --- công nghệ phát hiện từ code
    techs_by_repo = {r["name"]: detect_stack(r) for r in repos}
    freq = Counter(t for ts in techs_by_repo.values() for t in ts if not t.startswith("AI:"))
    techs = [t for t, _ in freq.most_common() if t not in langs]

    # --- hoạt động
    try:
        series = daily_activity(fetch_events())
        (svg / "activity.svg").write_text(build_activity_svg(series), encoding="utf-8")
        recent = sum(v for _, v in series)
    except Exception as e:
        print("activity skipped:", e)
        recent = 0
    user = None
    try:
        user = api(f"https://api.github.com/users/{USER}")
        (svg / "badges.svg").write_text(build_badges_svg(user, repos, totals, recent), encoding="utf-8")
    except Exception as e:
        print("badges skipped:", e)
    ctotal = 0
    try:
        page = fetch_calendar_html()
        cells, ctotal = parse_calendar(page)
        cur, cur_r, lon, lon_r, active = streaks(page)
        (svg / "streak.svg").write_text(widgets.build_streak_svg(ctotal, cur, lon, cur_r, lon_r, active), encoding="utf-8")
        (svg / "snake.svg").write_text(build_snake_svg(cells, ctotal), encoding="utf-8")
        (svg / "contrib3d.svg").write_text(build_3d_svg(cells, ctotal), encoding="utf-8")
    except Exception as e:
        print("calendar skipped:", e)

    # --- sách Bách Khoa Backend (đọc từ vuhoang.click, lỗi thì dùng bản lưu lần trước)
    book_file = ROOT / ".github" / "book.json"
    book = extras.fetch_book()
    if book:
        book_file.write_text(json.dumps(book, ensure_ascii=False, indent=1), encoding="utf-8")
    elif book_file.exists():
        book = json.loads(book_file.read_text(encoding="utf-8"))
    if book:
        (svg / "book.svg").write_text(extras.build_book_svg(book), encoding="utf-8")

    # --- repo mới nhất + commit mới nhất
    latest = sorted(repos, key=lambda x: x["pushed_at"], reverse=True)[0]
    msg, when = "—", latest["pushed_at"]
    try:
        c = api(f"https://api.github.com/repos/{USER}/{latest['name']}/commits?per_page=1")[0]["commit"]
        msg, when = c["message"].splitlines()[0], c["author"]["date"]
    except Exception as e:
        print("commit skipped:", e)
    if len(msg) > 48:
        msg = msg[:47] + "…"
    followers = user["followers"] if user else 0

    # --- terminal động
    stack_line = []
    core = [t for t in techs if t not in MINOR_TECH] + [t for t in techs if t in MINOR_TECH]
    for name in langs[:2] + core + langs[2:]:
        if name not in stack_line and len(" • ".join(stack_line + [name])) <= 66:
            stack_line.append(name)
    lines = [("$ ", "whoami", None), ("", f"{HANDLE} · full-stack developer · ai-assisted · vietnam", "out"),
             ("$ ", "cat stack.txt", None), ("", " • ".join(stack_line), "out2"),
             ("$ ", f"git log -1 {latest['name']}", None), ("", f'"{msg}" · {rel_time(when)}', "out3"),
             ("$ ", "./status.sh", None), ("", f"● {len(repos)} repo  ● {followers} followers  ● {ctotal} đóng góp/năm", "ok")]
    (svg / "terminal.svg").write_text(widgets.build_terminal_svg(HANDLE, lines), encoding="utf-8")

    # --- thanh công nghệ + icon
    (svg / "skills-marquee.svg").write_text(widgets.build_marquee_svg(langs[:10] or ["GitHub"], techs[:14] or langs), encoding="utf-8")

    # --- dự án nổi bật (ghim + lấp đầy bằng repo mới nhất)
    picked = pick_featured(repos, techs_by_repo)
    (svg / "projects").mkdir(parents=True, exist_ok=True)
    keep = set()
    for r, desc, tags, accent in picked:
        (svg / "projects" / f"{r['name']}.svg").write_text(build_project_card(r, desc, tags, accent), encoding="utf-8")
        keep.add(f"{r['name']}.svg")
    for f in (svg / "projects").glob("*.svg"):
        if f.name not in keep:
            f.unlink()
    cards = "\n".join(f'<a href="{r["html_url"]}"><img width="49%" src="svg/projects/{r["name"]}.svg" alt="{r["name"]}"/></a>' for r, *_ in picked)
    rest = [r for r in repos if r["name"] not in {p[0]["name"] for p in picked}]

    # --- hero động
    stars = sum(r["stargazers_count"] for r in repos)
    roles = ["Full-stack Developer · AI-assisted", "Từ ý tưởng đến sản phẩm chạy thật, end-to-end",
             "Backend vững · Frontend nhanh · AI trong tay", "Đang viết bộ sách Bách Khoa Backend",
             f"Mới nhất: {latest['name']} · {rel_time(when)}"]
    hero_stats = [(len(repos), "repo", "#36bcf7"), (followers, "followers", "#bc8cff"),
                  (stars, "sao", "#e3b341"), (ctotal, "đóng góp / năm", "#7ee787")]
    (svg / "hero.svg").write_text(widgets.build_hero_svg(HERO_NAME, HANDLE, roles, hero_stats), encoding="utf-8")

    # --- khung 30 giây + nút bấm
    (svg / "pitch.svg").write_text(extras.build_pitch_svg(len(repos), ctotal, book["chapters"] if book else 0), encoding="utf-8")
    for name, label, kind, color, w in (("btn-projects", "Xem dự án", "primary", "#36bcf7", 170), ("btn-book", "Đọc sách", "ghost", "#bc8cff", 150),
                                        ("btn-contact", "Liên hệ", "ghost", "#f778ba", 150), ("btn-cv", "Tải CV", "ghost", "#7ee787", 140)):
        (svg / f"{name}.svg").write_text(extras.build_button_svg(label, kind, color, w), encoding="utf-8")

    # email lấy từ liên kết mailto: đã công khai trong README, không ghi cứng trong script
    m = re.search(r"mailto:([^)\s\"'>]+)", (ROOT / "README.md").read_text(encoding="utf-8"))
    if m:
        (svg / "contact.svg").write_text(widgets.build_contact_svg(m.group(1)), encoding="utf-8")

    # --- radar kỹ năng + quy trình làm việc + công cụ AI + demo
    (svg / "skillmap.svg").write_text(widgets.build_radar_svg(skill_details(repos, techs_by_repo)), encoding="utf-8")
    (svg / "workflow.svg").write_text(widgets.build_workflow_svg(
        [("Ý tưởng", "Xác định bài toán và người dùng"), ("Đặc tả", "Yêu cầu, luồng dữ liệu, ràng buộc"),
         ("Code cùng AI", "AI viết nhanh, mình điều hướng"), ("Review & Test", "Đọc từng thay đổi, kiểm thử luồng chính"),
         ("Deploy", "CI/CD và container hóa"), ("Vận hành", "Theo dõi, sửa lỗi, cải tiến")],
        [("Mình quyết định kiến trúc", "AI đề xuất, người chịu trách nhiệm"),
         ("Bảo mật & phân quyền", "Tự rà soát, không giao hoàn toàn cho AI"),
         ("Không merge thứ chưa hiểu", "Đọc và hiểu trước khi đưa vào code")]), encoding="utf-8")
    demos = [f"[**{r['name']}**]({r['homepage'].strip()})" for r, *_ in picked if (r.get("homepage") or "").strip()]
    demos_md = ("🔗 **Live demo:** " + " · ".join(demos)) if demos else ""

    # --- quote + footer
    now_vn = datetime.now(timezone(timedelta(hours=7)))
    (svg / "quote.svg").write_text(widgets.build_quote_svg(widgets.pick_quote(now_vn)), encoding="utf-8")
    (svg / "footer.svg").write_text(widgets.build_footer_svg("Tự động cập nhật lúc " + now_vn.strftime("%H:%M %d/%m/%Y") + " (GMT+7)"), encoding="utf-8")

    # --- ghi README
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    (svg / "recent").mkdir(parents=True, exist_ok=True)
    text = replace_block(text, "RECENT", build_recent_block(repos, svg / "recent"))
    text = replace_block(text, "PROJECTS", cards)
    text = replace_block(text, "AITOOLS", ai_badges(repos, techs_by_repo))
    text = replace_block(text, "DEMOS", demos_md)
    text = replace_block(text, "ENPROJ", build_en_projects(picked))
    text = replace_block(text, "WEEKLY", digest.build(api, USER, repos, ROOT))
    text = replace_block(text, "MORE", build_more_table(rest, techs_by_repo))
    readme.write_text(text, encoding="utf-8")
    print("updated", len(repos), "repos; techs:", ", ".join(techs[:12]))


if __name__ == "__main__":
    main()
