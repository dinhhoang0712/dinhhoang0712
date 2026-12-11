"""Khung "30 giây", thẻ sách Bách Khoa Backend, nút bấm và bộ nhận diện (avatar, social preview).

Số liệu sách lấy từ trang vuhoang.click:
  1. Ưu tiên /toc.json nếu trang có xuất file này (cách bền nhất).
  2. Không có thì đọc mục lục nằm trong bundle JS của trang.
  3. Cả hai đều lỗi thì dùng bản lưu .github/book.json từ lần chạy thành công trước.
"""
import html
import json
import re
import urllib.request

SITE = "https://vuhoang.click"
PALETTE = ["#36bcf7", "#bc8cff", "#f778ba", "#7ee787", "#ffa657", "#79c0ff"]
FONT = "Segoe UI,Helvetica,Arial,sans-serif"


def http_text(url, limit=8_000_000):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-updater"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read(limit).decode("utf-8", "ignore")


# ---------------------------------------------------------------- sách
def parse_toc_markdown(js):
    """Đọc mục lục dạng markdown (## Phần X — Tên, mỗi chương một dòng bảng) trong bundle JS."""
    i = js.find("— Mục Lục")
    if i < 0:
        return None
    j = js.find("chương ·", i)
    seg = js[i: j if j > i else i + 400_000]
    parts = []
    for line in seg.splitlines():
        m = re.match(r"##\s+Phần\s+([IVXL]+)\s+—\s+(.+?)\s*$", line)
        if m:
            parts.append({"roman": m.group(1), "name": m.group(2), "chapters": 0})
        elif parts and re.match(r"\|\s*\d+\s*\|", line):
            parts[-1]["chapters"] += 1
    parts = [p for p in parts if p["chapters"]]
    return parts or None


def parse_toc_json(text):
    data = json.loads(text)
    items = data.get("parts") if isinstance(data, dict) else data
    parts = []
    for k, p in enumerate(items or []):
        name = p.get("name") or p.get("title")
        n = len(p["chapters"]) if isinstance(p.get("chapters"), list) else int(p.get("chapters", 0))
        if name and n:
            parts.append({"roman": p.get("roman") or _roman(k + 1), "name": name, "chapters": n})
    return parts or None


def _roman(n):
    out = ""
    for v, s in ((10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out, n = out + s, n - v
    return out


def fetch_book():
    """Trả về {'parts': [...], 'chapters': N} hoặc None."""
    parts = None
    try:
        parts = parse_toc_json(http_text(SITE + "/toc.json", 500_000))
    except Exception:
        pass
    if not parts:
        try:
            page = http_text(SITE)
            m = re.search(r'src="(/assets/index-[^"]+\.js)"', page)
            if m:
                parts = parse_toc_markdown(http_text(SITE + m.group(1)))
        except Exception as e:
            print("book skipped:", type(e).__name__)
    if not parts:
        return None
    return {"parts": parts, "chapters": sum(p["chapters"] for p in parts)}


# ---------------------------------------------------------------- khung 30 giây
def build_pitch_svg(repos, contributions, chapters):
    W, H = 1000, 232
    rows = [
        ("AI", "#36bcf7", [("Full-stack developer · sinh viên Kỹ thuật phần mềm · dùng Claude để đi nhanh", None)]),
        ("LÀM GÌ", "#bc8cff", [("SaaS đa tenant · microservices · RAG & AI agents · triển khai chạy thật", None)]),
        ("BẰNG CHỨNG", "#7ee787", [(str(repos), "#7ee787"), (" repo công khai  ·  ", None), (str(contributions), "#7ee787"),
                                   (" đóng góp/năm  ·  ", None), (str(chapters), "#7ee787"), (" chương sách đang viết", None)]),
    ]
    out = []
    for i, (label, color, spans) in enumerate(rows):
        y = 100 + i * 46
        tspans = "".join(
            f'<tspan fill="{c}" font-weight="800">{html.escape(t)}</tspan>' if c else f'<tspan>{html.escape(t)}</tspan>' for t, c in spans)
        b = 0.3 + i * 0.35
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{b:.2f}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="-14 0" to="0 0" dur=".5s" begin="{b:.2f}s" fill="freeze"/>'
            f'<rect x="40" y="{y-22}" width="128" height="32" rx="16" fill="{color}" fill-opacity=".14" stroke="{color}" stroke-opacity=".75"/>'
            f'<text x="104" y="{y-1}" text-anchor="middle" fill="{color}" font-size="13" font-weight="800" letter-spacing="1.2">{label}</text>'
            f'<text x="190" y="{y}" fill="#e6edf3" font-size="18">{tspans}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">
<defs>
<linearGradient id="pg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#36bcf7"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
<radialGradient id="pglow" cx=".1" cy=".0" r=".9"><stop offset="0" stop-color="#36bcf7" stop-opacity=".16"/><stop offset="1" stop-color="#36bcf7" stop-opacity="0"/></radialGradient>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="#0d1117"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="url(#pglow)"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="none" stroke="#30363d"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="none" stroke="url(#pg)" stroke-width="2.5" pathLength="100" stroke-dasharray="18 82"><animate attributeName="stroke-dashoffset" from="0" to="-100" dur="7s" repeatCount="indefinite"/></rect>
<circle cx="46" cy="40" r="5" fill="#3fb950"><animate attributeName="opacity" values="1;.3;1" dur="1.8s" repeatCount="indefinite"/></circle>
<text x="62" y="45" fill="#9da7b3" font-size="13" font-weight="700" letter-spacing="2.4">30 GIÂY ĐỂ HIỂU MÌNH</text>
{''.join(out)}
</svg>'''


def build_button_svg(label, kind="ghost", color="#36bcf7", width=160):
    H = 46
    fill = f'fill="url(#bg)"' if kind == "primary" else f'fill="{color}" fill-opacity=".10"'
    stroke = "" if kind == "primary" else f'stroke="{color}" stroke-opacity=".8"'
    txt = "#0d1117" if kind == "primary" else "#e6edf3"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{H}" viewBox="0 0 {width} {H}" font-family="{FONT}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#36bcf7"/><stop offset="1" stop-color="#bc8cff"/></linearGradient>
<clipPath id="c"><rect x="1" y="1" width="{width-2}" height="{H-2}" rx="23"/></clipPath></defs>
<rect x="1" y="1" width="{width-2}" height="{H-2}" rx="23" {fill} {stroke}/>
<g clip-path="url(#c)"><rect x="-60" y="0" width="36" height="{H}" fill="#fff" fill-opacity=".22" transform="skewX(-20)"><animate attributeName="x" values="-60;{width+40}" dur="3.4s" repeatCount="indefinite"/></rect></g>
<text x="{width/2-8}" y="29" text-anchor="middle" fill="{txt}" font-size="15" font-weight="800">{html.escape(label)}</text>
<path d="M{width/2+len(label)*3.9+4:.0f} 23 h12 m-5 -5 l5 5 l-5 5" fill="none" stroke="{txt}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''


# ---------------------------------------------------------------- thẻ sách
def _short(text, n=30):
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def build_book_svg(book):
    parts, chapters = book["parts"], book["chapters"]
    W, X0, XMAX = 1000, 290, 960
    chips, x, y, row_h = [], X0, 204, 40
    for i, p in enumerate(parts):
        c = PALETTE[i % len(PALETTE)]
        label = f'{_short(p["name"])}  ·  {p["chapters"]}'
        w = len(label) * 6.5 + 50
        if x + w > XMAX:
            x, y = X0, y + row_h
        chips.append(
            f'<g transform="translate({x:.0f},{y})" opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".4s" begin="{0.5+i*0.09:.2f}s" fill="freeze"/>'
            f'<rect width="{w:.0f}" height="30" rx="15" fill="{c}" fill-opacity=".10" stroke="{c}" stroke-opacity=".6"/>'
            f'<circle cx="16" cy="15" r="9" fill="{c}" fill-opacity=".25"/>'
            f'<text x="16" y="19" text-anchor="middle" fill="{c}" font-size="9.5" font-weight="800">{p["roman"]}</text>'
            f'<text x="34" y="20" fill="#d0d7de" font-size="12.5">{html.escape(label)}</text></g>')
        x += w + 10
    H = max(300, y + 30 + 62)
    cy = H - 28
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">
<defs>
<linearGradient id="bk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1f6feb"/><stop offset=".55" stop-color="#7c4dff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
<linearGradient id="bt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#36bcf7"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
<radialGradient id="bglow" cx=".12" cy=".5" r=".7"><stop offset="0" stop-color="#7c4dff" stop-opacity=".28"/><stop offset="1" stop-color="#7c4dff" stop-opacity="0"/></radialGradient>
<filter id="blur"><feGaussianBlur stdDeviation="6"/></filter>
<clipPath id="cv"><rect width="176" height="250" rx="8"/></clipPath>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="#0d1117"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="url(#bglow)"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="none" stroke="#30363d"/>
<ellipse cx="150" cy="{H/2+128:.0f}" rx="74" ry="9" fill="#000" opacity=".55" filter="url(#blur)"/>
<g transform="translate(62,{H/2-130:.0f})">
<animateTransform attributeName="transform" type="translate" values="62 {H/2-130:.0f};62 {H/2-138:.0f};62 {H/2-130:.0f}" dur="4s" repeatCount="indefinite"/>
<rect width="176" height="250" rx="8" fill="url(#bk)"/>
<rect width="16" height="250" rx="8" fill="#000" fill-opacity=".28"/>
<rect x="30" y="34" width="120" height="3" rx="1.5" fill="#fff" fill-opacity=".7"/>
<text x="30" y="84" fill="#fff" font-size="20" font-weight="900" letter-spacing=".5">BÁCH KHOA</text>
<text x="30" y="112" fill="#fff" font-size="20" font-weight="900" letter-spacing=".5">BACKEND</text>
<rect x="30" y="128" width="46" height="3" rx="1.5" fill="#fff" fill-opacity=".7"/>
<text x="30" y="214" fill="#fff" fill-opacity=".85" font-size="13" font-weight="700">{chapters} chương</text>
<text x="30" y="232" fill="#fff" fill-opacity=".6" font-size="11">Vũ Đình Hoàng</text>
<g clip-path="url(#cv)"><rect x="-40" y="0" width="30" height="250" fill="#fff" fill-opacity=".16" transform="skewX(-16)"><animate attributeName="x" values="-50;240" dur="5s" repeatCount="indefinite"/></rect></g>
</g>
<text x="{X0}" y="62" fill="#f0f6fc" font-size="30" font-weight="800">Bách Khoa Backend</text>
<text x="{X0}" y="90" fill="#9da7b3" font-size="15">Bộ sách tiếng Việt về kiến trúc backend hiện đại: từ hệ điều hành, hệ phân tán, bảo mật</text>
<text x="{X0}" y="110" fill="#9da7b3" font-size="15">đến DevOps, Cloud, Data và AI. Mình đang viết và cập nhật liên tục.</text>
<g transform="translate({X0},{170})">
<text x="0" y="0" fill="url(#bt)" font-size="44" font-weight="900">{chapters}</text><text x="{len(str(chapters))*25+8}" y="0" fill="#8b949e" font-size="14">chương</text>
<text x="170" y="0" fill="url(#bt)" font-size="44" font-weight="900">{len(parts)}</text><text x="{170+len(str(len(parts)))*25+8}" y="0" fill="#8b949e" font-size="14">phần</text>
</g>
{''.join(chips)}
<text x="{X0}" y="{cy}" fill="#36bcf7" font-size="15" font-weight="700">vuhoang.click/bach-khoa-backend<animate attributeName="opacity" values="1;.55;1" dur="2.4s" repeatCount="indefinite"/></text>
</svg>'''


# ---------------------------------------------------------------- bộ nhận diện
def _monogram(cx, cy, r):
    """Vòng gradient + 2 chữ 'hv' kiểu code: dấu nhắc > và con trỏ."""
    return f'''<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0d1117"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#mg)" stroke-width="{r*0.045:.1f}"/>
<text x="{cx-r*0.09:.0f}" y="{cy+r*0.22:.0f}" text-anchor="middle" fill="url(#mg)" font-family="Consolas,Menlo,monospace" font-size="{r*0.74:.0f}" font-weight="800" letter-spacing="-{r*0.02:.0f}">hv</text>
<rect x="{cx+r*0.27:.0f}" y="{cy+r*0.12:.0f}" width="{r*0.22:.0f}" height="{r*0.075:.0f}" rx="{r*0.03:.0f}" fill="#f778ba"/>'''


def build_avatar_svg(size=800):
    c = size / 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
<defs><linearGradient id="mg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#36bcf7"/><stop offset=".55" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
<radialGradient id="bgg" cx=".3" cy=".25" r=".9"><stop offset="0" stop-color="#1b2433"/><stop offset="1" stop-color="#0d1117"/></radialGradient></defs>
<rect width="{size}" height="{size}" fill="url(#bgg)"/>
{_monogram(c, c, size*0.36)}
</svg>'''


def build_social_svg(name, handle, tagline, stats):
    """1280x640: ảnh xem trước khi chia sẻ link repo. stats: [(giá trị, nhãn)]"""
    W, H = 1280, 640
    chips = "".join(
        f'<g transform="translate({96+i*230},470)"><rect width="206" height="86" rx="16" fill="#161b22" stroke="#30363d"/>'
        f'<text x="24" y="44" fill="{PALETTE[i % 6]}" font-size="34" font-weight="900">{html.escape(str(v))}</text>'
        f'<text x="24" y="68" fill="#8b949e" font-size="15">{html.escape(l)}</text></g>' for i, (v, l) in enumerate(stats))
    nodes = [(980, 120), (1100, 210), (1180, 90), (1040, 300), (900, 230), (1200, 330), (1120, 420)]
    links = "".join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#30363d" stroke-width="2"/>'
                    for a, b in zip(nodes, nodes[1:] + nodes[:1]))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{5+i%3*2}" fill="{PALETTE[i % 6]}"/>' for i, (x, y) in enumerate(nodes))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">
<defs><linearGradient id="mg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#36bcf7"/><stop offset=".55" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
<radialGradient id="a1" cx=".15" cy=".1" r=".8"><stop offset="0" stop-color="#36bcf7" stop-opacity=".26"/><stop offset="1" stop-color="#36bcf7" stop-opacity="0"/></radialGradient>
<radialGradient id="a2" cx=".9" cy=".8" r=".7"><stop offset="0" stop-color="#f778ba" stop-opacity=".22"/><stop offset="1" stop-color="#f778ba" stop-opacity="0"/></radialGradient></defs>
<rect width="{W}" height="{H}" fill="#0d1117"/><rect width="{W}" height="{H}" fill="url(#a1)"/><rect width="{W}" height="{H}" fill="url(#a2)"/>
{links}{dots}
<g transform="translate(96,66)">{_monogram(70, 70, 70)}</g>
<text x="96" y="296" fill="#f0f6fc" font-size="72" font-weight="900">{html.escape(name)}</text>
<text x="98" y="342" fill="url(#mg)" font-size="30" font-weight="800" font-family="Consolas,Menlo,monospace">@{html.escape(handle)}</text>
<text x="98" y="396" fill="#9da7b3" font-size="26">{html.escape(tagline)}</text>
{chips}
</svg>'''
