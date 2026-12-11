"""SVG động dùng dữ liệu thật: terminal giới thiệu và thanh công nghệ chạy ngang."""
import html

CW = 9.0  # độ rộng 1 ký tự monospace ở cỡ chữ 15


def build_terminal_svg(handle, lines):
    """lines: [(prompt, text, kind)] - kind None = lệnh (gõ chậm), còn lại = kết quả."""
    colors = {None: "#c9d1d9", "out": "#7ee787", "out2": "#79c0ff", "out3": "#d2a8ff", "ok": "#ffa657"}
    W, H, LH, X0, Y0 = 820, 340, 30, 28, 92
    t, body, covers = 0.6, [], []
    for i, (pr, txt, kind) in enumerate(lines):
        y = Y0 + i * LH
        full = pr + txt
        w = len(full) * CW + 6
        dur = max(0.4, len(full) * 0.045) if kind is None else 0.5
        prompt = f'<tspan fill="#ff7b72">{html.escape(pr)}</tspan>' if pr else ""
        body.append(f'<text x="{X0}" y="{y}" fill="{colors[kind]}" xml:space="preserve">{prompt}{html.escape(txt)}</text>')
        covers.append(
            f'<rect x="{X0}" y="{y-20}" width="{w}" height="28" fill="#0d1117">'
            f'<animate attributeName="x" from="{X0}" to="{X0+w}" dur="{dur:.2f}s" begin="{t:.2f}s" fill="freeze"/>'
            f'<animate attributeName="width" from="{w}" to="0" dur="{dur:.2f}s" begin="{t:.2f}s" fill="freeze"/></rect>')
        t += dur + 0.35
    cur_y = Y0 + len(lines) * LH
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#36bcf7"><animate attributeName="stop-color" values="#36bcf7;#bc8cff;#f778ba;#36bcf7" dur="6s" repeatCount="indefinite"/></stop><stop offset="1" stop-color="#bc8cff"><animate attributeName="stop-color" values="#bc8cff;#f778ba;#36bcf7;#bc8cff" dur="6s" repeatCount="indefinite"/></stop></linearGradient>
</defs>
<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="14" fill="#0d1117" stroke="url(#bd)" stroke-width="2" filter="url(#glow)"/>
<rect x="4" y="4" width="{W-8}" height="44" rx="14" fill="#21262d"/>
<rect x="4" y="30" width="{W-8}" height="18" fill="#21262d"/>
<circle cx="32" cy="26" r="7" fill="#ff5f56"/><circle cx="56" cy="26" r="7" fill="#ffbd2e"/><circle cx="80" cy="26" r="7" fill="#27c93f"/>
<text x="{W/2}" y="31" text-anchor="middle" font-family="Consolas,Menlo,monospace" font-size="13" fill="#8b949e">{html.escape(handle)}@github — zsh — 80×24</text>
<g font-family="Consolas,'Fira Code',Menlo,monospace" font-size="15">
{''.join(body)}
{''.join(covers)}
<text x="{X0}" y="{cur_y}" fill="#ff7b72" font-family="Consolas,monospace" font-size="15">$ <tspan fill="#c9d1d9">▋<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan></text>
</g>
</svg>'''


PAL = ["#36bcf7", "#bc8cff", "#f778ba", "#7ee787", "#ffa657", "#79c0ff"]


def _marquee_row(words, y, direction, dur):
    x, items = 0.0, []
    for k, w in enumerate(words):
        pw = len(w) * 9.2 + 40
        c = PAL[k % len(PAL)]
        items.append((x, pw, c, w))
        x += pw + 16
    total = x

    def pill(px, pw, c, w):
        return (f'<g transform="translate({px:.1f},{y})"><rect width="{pw:.1f}" height="38" rx="19" fill="{c}" fill-opacity="0.12" stroke="{c}" stroke-width="1.5"/>'
                f'<circle cx="18" cy="19" r="4" fill="{c}"/><text x="30" y="24.5" fill="#e6edf3" font-size="15">{html.escape(w)}</text></g>')

    body = "".join(pill(px, pw, c, w) for px, pw, c, w in items) + "".join(pill(px + total, pw, c, w) for px, pw, c, w in items)
    frm, to = (0, -total) if direction < 0 else (-total, 0)
    return f'<g><animateTransform attributeName="transform" type="translate" from="{frm:.1f} 0" to="{to:.1f} 0" dur="{dur}s" repeatCount="indefinite"/>{body}</g>'


def build_marquee_svg(row1, row2):
    # lặp đủ dài để một vòng luôn rộng hơn khung 1200px
    def fill(words):
        words = list(words) or ["GitHub"]
        while sum(len(w) * 9.2 + 56 for w in words) < 1300:
            words += words
        return words
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="130" viewBox="0 0 1200 130">
<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff" stop-opacity="1"/><stop offset=".92" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m"><rect width="1200" height="130" fill="url(#fade)"/></mask></defs>
<g mask="url(#m)" font-family="Segoe UI,Helvetica,Arial,sans-serif" font-weight="600">
{_marquee_row(fill(row1), 8, -1, 40)}
{_marquee_row(fill(row2), 74, 1, 46)}
</g></svg>'''


# ---------------------------------------------------------------- hero
def _cycle(k, n):
    """keyTimes/values để dòng k trong n dòng hiện lần lượt (mờ vào, giữ, mờ ra)."""
    a, b = k / n, (k + 1) / n
    pts = {0.0: 0, 1.0: 0, a: 0, a + (b - a) * 0.12: 1, a + (b - a) * 0.88: 1, b: 0}
    ts = sorted(pts)
    return ";".join(f"{t:.4f}" for t in ts), ";".join(str(pts[t]) for t in ts)


def build_hero_svg(name, handle, roles, stats):
    """stats: [(giá trị, nhãn, màu)]"""
    import random
    rnd = random.Random(11)
    W, H = 1000, 340
    parts = []
    # --- cực quang
    for i, (cx, cy, col, dx, dy, dur) in enumerate([(220, 90, "#36bcf7", 120, 40, 16), (520, 250, "#bc8cff", -140, -30, 19), (820, 110, "#f778ba", -100, 50, 22)]):
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="210" fill="url(#aur{i})"><animate attributeName="cx" values="{cx};{cx+dx};{cx}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{cy};{cy+dy};{cy}" dur="{dur*1.3:.0f}s" repeatCount="indefinite"/></circle>')
    # --- mạng lưới chấm sáng
    nodes = []
    for _ in range(34):
        nodes.append((rnd.uniform(20, W - 20), rnd.uniform(16, H - 16), rnd.uniform(-14, 14), rnd.uniform(-10, 10), rnd.uniform(6, 12)))
    lines, dots = [], []
    for i, (x, y, dx, dy, d) in enumerate(nodes):
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.choice([1.4, 1.9, 2.4])}" fill="#9ecbff" opacity=".7">'
                    f'<animate attributeName="cx" values="{x:.1f};{x+dx:.1f};{x:.1f}" dur="{d:.1f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="cy" values="{y:.1f};{y+dy:.1f};{y:.1f}" dur="{d:.1f}s" repeatCount="indefinite"/></circle>')
        for j in range(i + 1, len(nodes)):
            x2, y2, dx2, dy2, d2 = nodes[j]
            if (x - x2) ** 2 + (y - y2) ** 2 < 125 ** 2 and abs(d - d2) < 99:
                # hai đầu mút trôi theo từng chấm
                lines.append(
                    f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#58a6ff" stroke-opacity=".22" stroke-width="1">'
                    f'<animate attributeName="x1" values="{x:.1f};{x+dx:.1f};{x:.1f}" dur="{d:.1f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y1" values="{y:.1f};{y+dy:.1f};{y:.1f}" dur="{d:.1f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="x2" values="{x2:.1f};{x2+dx2:.1f};{x2:.1f}" dur="{d2:.1f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y2" values="{y2:.1f};{y2+dy2:.1f};{y2:.1f}" dur="{d2:.1f}s" repeatCount="indefinite"/></line>')
    # --- vai trò xoay vòng
    role_svg = []
    for k, r in enumerate(roles):
        kt, vals = _cycle(k, len(roles))
        role_svg.append(
            f'<text x="{W/2}" y="214" text-anchor="middle" fill="#c9d1d9" font-size="23" font-weight="500" opacity="0">{html.escape(r)}'
            f'<animate attributeName="opacity" dur="{len(roles)*3.6}s" repeatCount="indefinite" keyTimes="{kt}" values="{vals}"/></text>')
    # --- chỉ số
    cw, gap = 196, 14
    x0 = (W - (len(stats) * cw + (len(stats) - 1) * gap)) / 2
    chips = []
    for i, (val, label, col) in enumerate(stats):
        x = x0 + i * (cw + gap)
        chips.append(
            f'<g transform="translate({x:.1f},262)" opacity="0"><set attributeName="opacity" to="1" begin="{0.6+i*0.15:.2f}s" fill="freeze"/>'
            f'<rect width="{cw}" height="46" rx="23" fill="#0d1117" fill-opacity=".72" stroke="{col}" stroke-opacity=".75" stroke-width="1.5"/>'
            f'<circle cx="24" cy="23" r="5" fill="{col}"><animate attributeName="opacity" values="1;.35;1" dur="2.6s" begin="{i*.4}s" repeatCount="indefinite"/></circle>'
            f'<text x="40" y="30" fill="#f0f6fc" font-size="20" font-weight="800">{html.escape(str(val))}</text>'
            f'<text x="{40 + len(str(val))*12.5 + 8:.1f}" y="29.5" fill="#8b949e" font-size="13.5" font-weight="600">{html.escape(label)}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs>
<radialGradient id="aur0"><stop offset="0" stop-color="#36bcf7" stop-opacity=".30"/><stop offset="1" stop-color="#36bcf7" stop-opacity="0"/></radialGradient>
<radialGradient id="aur1"><stop offset="0" stop-color="#bc8cff" stop-opacity=".30"/><stop offset="1" stop-color="#bc8cff" stop-opacity="0"/></radialGradient>
<radialGradient id="aur2"><stop offset="0" stop-color="#f778ba" stop-opacity=".26"/><stop offset="1" stop-color="#f778ba" stop-opacity="0"/></radialGradient>
<linearGradient id="tg" gradientUnits="userSpaceOnUse" x1="250" y1="0" x2="750" y2="0" spreadMethod="reflect">
<stop offset="0" stop-color="#36bcf7"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/>
<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="1000 0" dur="7s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#36bcf7"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
<filter id="blur" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
<clipPath id="clip"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22"/></clipPath>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="#0d1117"/>
<g clip-path="url(#clip)">
{''.join(parts)}
{''.join(lines)}{''.join(dots)}
<rect x="0" y="0" width="{W}" height="2" fill="#58a6ff" opacity=".35"><animate attributeName="y" values="0;{H}" dur="7s" repeatCount="indefinite"/></rect>
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="none" stroke="url(#edge)" stroke-width="2" pathLength="100" stroke-dasharray="22 78"><animate attributeName="stroke-dashoffset" from="0" to="-100" dur="8s" repeatCount="indefinite"/></rect>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="none" stroke="#30363d"/>
<text x="34" y="46" fill="#58a6ff" font-family="Consolas,Menlo,monospace" font-size="15">~/{html.escape(handle)}</text>
<g transform="translate({W-34},41)"><circle cx="-158" cy="0" r="5" fill="#3fb950"><animate attributeName="opacity" values="1;.3;1" dur="1.8s" repeatCount="indefinite"/></circle>
<text x="0" y="5" text-anchor="end" fill="#8b949e" font-family="Consolas,Menlo,monospace" font-size="14">online · Việt Nam</text></g>
<g transform="translate({W/2},0)"><g transform="translate(-{W/2},0)">
<text x="{W/2}" y="152" text-anchor="middle" font-size="70" font-weight="800" fill="#bc8cff" opacity=".55" filter="url(#blur)">{html.escape(name)}</text>
<text x="{W/2}" y="152" text-anchor="middle" font-size="70" font-weight="800" fill="url(#tg)" opacity="0">{html.escape(name)}
<set attributeName="opacity" to="1" begin="0.1s" fill="freeze"/></text>
<text x="{W/2}" y="186" text-anchor="middle" font-family="Consolas,Menlo,monospace" font-size="17" fill="#36bcf7" letter-spacing="3">@{html.escape(handle)}<tspan fill="#c9d1d9">▋<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan></text>
</g></g>
{''.join(role_svg)}
{''.join(chips)}
</svg>'''


# ---------------------------------------------------------------- quote + footer
QUOTES = [
    ("Premature optimization is the root of all evil.", "Donald Knuth",
     "Tối ưu hóa quá sớm là gốc rễ của mọi tai họa."),
    ("Programs must be written for people to read, and only incidentally for machines to execute.", "Harold Abelson",
     "Chương trình trước hết phải được viết cho con người đọc, máy chạy chỉ là chuyện phụ."),
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra",
     "Sự đơn giản là điều kiện tiên quyết của độ tin cậy."),
    ("Make it work, make it right, make it fast.", "Kent Beck",
     "Làm cho chạy được, làm cho đúng, rồi mới làm cho nhanh."),
    ("Any fool can write code that a computer can understand. Good programmers write code that humans can understand.", "Martin Fowler",
     "Ai cũng viết được code máy hiểu. Lập trình viên giỏi viết code người khác hiểu."),
    ("First, solve the problem. Then, write the code.", "John Johnson",
     "Hãy giải quyết vấn đề trước, rồi mới viết code."),
    ("The best way to predict the future is to invent it.", "Alan Kay",
     "Cách tốt nhất để dự đoán tương lai là tự tạo ra nó."),
    ("Talk is cheap. Show me the code.", "Linus Torvalds",
     "Nói thì dễ. Hãy cho tôi xem code."),
    ("Controlling complexity is the essence of computer programming.", "Brian Kernighan",
     "Kiểm soát sự phức tạp chính là cốt lõi của lập trình."),
    ("The most dangerous phrase in the language is: we've always done it this way.", "Grace Hopper",
     "Câu nguy hiểm nhất là: \"chúng ta vẫn luôn làm như vậy\"."),
    ("There are only two hard things in Computer Science: cache invalidation and naming things.", "Phil Karlton",
     "Khoa học máy tính chỉ có hai việc khó: vô hiệu hóa cache và đặt tên."),
    ("Measuring programming progress by lines of code is like measuring aircraft building progress by weight.", "Bill Gates",
     "Đo tiến độ lập trình bằng số dòng code cũng như đo tiến độ đóng máy bay bằng cân nặng."),
    ("Perfection is achieved not when there is nothing more to add, but when there is nothing left to take away.", "Antoine de Saint-Exupéry",
     "Hoàn hảo không phải khi không còn gì để thêm, mà khi không còn gì để bớt."),
    ("A distributed system is one in which the failure of a computer you didn't even know existed can render your own computer unusable.", "Leslie Lamport",
     "Hệ phân tán là hệ mà một máy bạn còn không biết tới hỏng cũng đủ làm máy của bạn không dùng được."),
    ("Code is like humor. When you have to explain it, it's bad.", "Cory House",
     "Code giống như câu đùa: phải giải thích thì tức là dở."),
    ("Software is eating the world.", "Marc Andreessen",
     "Phần mềm đang nuốt chửng thế giới."),
]


def pick_quote(now):
    return QUOTES[(now.toordinal() * 4 + now.hour // 6) % len(QUOTES)]


def _wrap(text, width):
    import textwrap
    return textwrap.wrap(text, width)


def build_quote_svg(quote):
    text, author, vi = quote
    W = 860
    q = _wrap(text, 62)
    t = _wrap(vi, 92)
    H = 64 + len(q) * 36 + 30 + len(t) * 22 + 54
    y = 84
    qsvg, delay = [], 0.2
    for ln in q:
        qsvg.append(f'<text x="92" y="{y}" fill="#e6edf3" font-size="25" font-style="italic" opacity="0">{html.escape(ln)}'
                    f'<set attributeName="opacity" to="1" begin="{delay:.2f}s" fill="freeze"/></text>')
        y += 36
        delay += 0.35
    y += 6
    asvg = (f'<text x="{W-44}" y="{y}" text-anchor="end" fill="#79c0ff" font-size="17" font-weight="700" opacity="0">— {html.escape(author)}'
            f'<set attributeName="opacity" to="1" begin="{delay:.2f}s" fill="freeze"/></text>')
    y += 34
    tsvg = []
    for ln in t:
        tsvg.append(f'<text x="92" y="{y}" fill="#8b949e" font-size="14.5" opacity="0">{html.escape(ln)}'
                    f'<set attributeName="opacity" to="1" begin="{delay+0.4:.2f}s" fill="freeze"/></text>')
        y += 22
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs>
<linearGradient id="qg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#36bcf7"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
<linearGradient id="qb" x1="0" x2="1"><stop offset="0" stop-color="#161b22"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="url(#qb)" stroke="#30363d"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="none" stroke="url(#qg)" stroke-width="2" pathLength="100" stroke-dasharray="16 84"><animate attributeName="stroke-dashoffset" from="0" to="-100" dur="9s" repeatCount="indefinite"/></rect>
<text x="30" y="118" fill="url(#qg)" font-size="130" font-family="Georgia,serif" font-weight="700" opacity=".9">“</text>
{''.join(qsvg)}{asvg}{''.join(tsvg)}
<text x="{W-44}" y="{H-20}" text-anchor="end" fill="#6e7681" font-size="12">↻ tự đổi sau mỗi 6 giờ</text>
<text x="92" y="{H-20}" fill="#6e7681" font-size="12">bản dịch tiếng Việt</text>
</svg>'''


def build_footer_svg(updated_text):
    W, H = 1000, 230
    def wave(color, opacity, amp, period, dur, y, direction):
        pts = " ".join(f"{'M' if i == 0 else 'L'}{i*10},{y + amp*__import__('math').sin(i*10*6.2832/period):.1f}" for i in range(0, 301))
        d = f"{pts} L3000,{H} L0,{H} Z"
        frm, to = (0, -period*2) if direction < 0 else (-period*2, 0)
        return (f'<path d="{d}" fill="{color}" fill-opacity="{opacity}"><animateTransform attributeName="transform" type="translate" '
                f'from="{frm} 0" to="{to} 0" dur="{dur}s" repeatCount="indefinite"/></path>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs>
<linearGradient id="fg" x1="0" x2="1"><stop offset="0" stop-color="#36bcf7"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
<filter id="fb" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="8"/></filter>
<clipPath id="fc"><rect x="0" y="0" width="{W}" height="{H}" rx="20"/></clipPath>
</defs>
<g clip-path="url(#fc)">
{wave("#36bcf7", .22, 14, 500, 14, 150, -1)}
{wave("#bc8cff", .26, 18, 400, 11, 164, 1)}
{wave("#f778ba", .30, 12, 300, 8, 182, -1)}
</g>
<text x="{W/2}" y="52" text-anchor="middle" fill="#f0f6fc" font-size="24" font-weight="700">Cảm ơn bạn đã ghé thăm</text>
<text x="{W/2}" y="80" text-anchor="middle" fill="#8b949e" font-size="15">Hãy cùng xây dựng điều gì đó thật tuyệt vời</text>
<g transform="translate({W/2},120)">
<rect x="-132" y="-24" width="264" height="48" rx="24" fill="url(#fg)" opacity=".55" filter="url(#fb)"><animate attributeName="opacity" values=".35;.7;.35" dur="2.6s" repeatCount="indefinite"/></rect>
<rect x="-132" y="-24" width="264" height="48" rx="24" fill="#0d1117" stroke="url(#fg)" stroke-width="2"/>
<g transform="translate(-100,0)"><polygon points="0.0,-11.0 2.7,-3.7 10.5,-3.4 4.4,1.4 6.5,8.9 0.0,4.6 -6.5,8.9 -4.4,1.4 -10.5,-3.4 -2.7,-3.7" fill="#e3b341"><animateTransform attributeName="transform" type="rotate" values="0;14;0;-14;0" dur="3s" repeatCount="indefinite"/></polygon></g>
<text x="-76" y="6" fill="#f0f6fc" font-size="16" font-weight="700">Tặng mình một ngôi sao</text>
</g>
<text x="{W/2}" y="{H-14}" text-anchor="middle" fill="#c9d1d9" fill-opacity=".8" font-size="12.5">{html.escape(updated_text)}</text>
</svg>'''


# ---------------------------------------------------------------- contact
def build_contact_svg(email):
    W, H = 1000, 170
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs>
<linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#36bcf7"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient>
<radialGradient id="cglow" cx=".85" cy=".5" r=".6"><stop offset="0" stop-color="#bc8cff" stop-opacity=".30"/><stop offset="1" stop-color="#bc8cff" stop-opacity="0"/></radialGradient>
<filter id="cb"><feGaussianBlur stdDeviation="7"/></filter>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="#0d1117"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="url(#cglow)"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="none" stroke="#30363d"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="none" stroke="url(#cg)" stroke-width="2.5" pathLength="100" stroke-dasharray="20 80"><animate attributeName="stroke-dashoffset" from="0" to="-100" dur="6s" repeatCount="indefinite"/></rect>
<text x="48" y="62" fill="#f0f6fc" font-size="30" font-weight="800">Cùng trò chuyện nhé</text>
<text x="48" y="92" fill="#9da7b3" font-size="16">Có ý tưởng, dự án hay cơ hội hợp tác? Mình rất muốn nghe.</text>
<text x="48" y="116" fill="#6e7681" font-size="14">Let's talk about backend, system design, or building something together.</text>
<g transform="translate(48,128)"><rect width="{len(email)*9.4+56:.0f}" height="30" rx="15" fill="#36bcf7" fill-opacity=".12" stroke="#36bcf7" stroke-opacity=".7"/>
<circle cx="18" cy="15" r="4" fill="#3fb950"><animate attributeName="opacity" values="1;.3;1" dur="1.8s" repeatCount="indefinite"/></circle>
<text x="32" y="20" fill="#e6edf3" font-size="14" font-weight="600">{html.escape(email)}</text></g>
<g transform="translate({W-190},{H/2})">
<circle r="58" fill="url(#cg)" opacity=".35" filter="url(#cb)"><animate attributeName="opacity" values=".2;.5;.2" dur="3s" repeatCount="indefinite"/></circle>
<circle r="44" fill="none" stroke="#36bcf7" stroke-opacity=".6"><animate attributeName="r" values="44;70" dur="2.6s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".6;0" dur="2.6s" repeatCount="indefinite"/></circle>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="3s" repeatCount="indefinite"/>
<rect x="-34" y="-23" width="68" height="46" rx="8" fill="#0d1117" stroke="url(#cg)" stroke-width="3"/>
<polyline points="-34,-17 0,8 34,-17" fill="none" stroke="url(#cg)" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/></g>
</g>
</svg>'''


# ---------------------------------------------------------------- radar kỹ năng
def build_radar_svg(details):
    """details: [(nhãn, điểm 0..1, màu, [công nghệ...])] - đúng 5 trục."""
    import math
    W, H = 900, 380
    cx, cy, R = 250, 214, 118
    n = len(details)
    ang = lambda i: -math.pi / 2 + i * 2 * math.pi / n
    pt = lambda i, r: (r * math.cos(ang(i)), r * math.sin(ang(i)))
    rings = "".join(
        '<polygon points="' + " ".join("%.1f,%.1f" % pt(i, R * k / 4) for i in range(n)) + '" fill="none" stroke="#30363d" stroke-width="1"/>'
        for k in range(1, 5))
    spokes = "".join('<line x1="0" y1="0" x2="%.1f" y2="%.1f" stroke="#30363d"/>' % pt(i, R) for i in range(n))
    poly = " ".join("%.1f,%.1f" % pt(i, R * max(0.12, d[1])) for i, d in enumerate(details))
    dots = "".join('<circle cx="%.1f" cy="%.1f" r="5" fill="%s" stroke="#0d1117" stroke-width="2"/>' % (*pt(i, R * max(0.12, d[1])), d[2]) for i, d in enumerate(details))
    labels = ""
    for i, d in enumerate(details):
        x, y = pt(i, R + 30)
        anchor = "middle" if abs(x) < 8 else ("start" if x > 0 else "end")
        labels += f'<text x="{x:.1f}" y="{y+5:.1f}" text-anchor="{anchor}" fill="{d[2]}" font-size="14" font-weight="700">{html.escape(d[0])}</text>'
    rows = []
    for i, (label, score, color, techs) in enumerate(details):
        y = 70 + i * 56
        bw = 330 * max(0.04, score)
        rows.append(
            f'<g transform="translate(520,{y})"><text x="0" y="0" fill="{color}" font-size="14" font-weight="700">{html.escape(label)}</text>'
            f'<text x="360" y="0" text-anchor="end" fill="#8b949e" font-size="12.5">{int(round(score*100))}%</text>'
            f'<rect x="0" y="9" width="360" height="8" rx="4" fill="#21262d"/>'
            f'<rect x="0" y="9" width="0" height="8" rx="4" fill="{color}"><animate attributeName="width" from="0" to="{bw*360/330:.1f}" dur="1.1s" begin="{0.2+i*0.15:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/></rect>'
            f'<text x="0" y="36" fill="#9da7b3" font-size="12.5">{html.escape(" · ".join(techs[:5]) or "—")}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#36bcf7"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#f778ba"/></linearGradient></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="#0d1117" stroke="#30363d"/>
<text x="28" y="36" fill="#f0f6fc" font-size="18" font-weight="700">Bản đồ kỹ năng</text>
<text x="28" y="56" fill="#8b949e" font-size="12.5">Tính tự động từ công nghệ phát hiện trong code của mình, không phải tự đánh giá</text>
<g transform="translate({cx},{cy})">{rings}{spokes}
<g><animateTransform attributeName="transform" type="scale" from="0" to="1" dur="1.2s" begin=".2s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/>
<polygon points="{poly}" fill="url(#rg)" fill-opacity=".30" stroke="url(#rg)" stroke-width="2.5" stroke-linejoin="round"/>{dots}</g>
{labels}</g>
{''.join(rows)}
</svg>'''


# ---------------------------------------------------------------- quy trình làm việc
def build_workflow_svg(steps, pledges):
    W, H = 1000, 330
    cols = ["#36bcf7", "#79c0ff", "#bc8cff", "#f778ba", "#ffa657", "#7ee787"]
    n = len(steps)
    x0, x1, ny = 88, W - 88, 96
    gap = (x1 - x0) / (n - 1)
    out = []
    for i in range(n - 1):
        xa, xb = x0 + i * gap + 38, x0 + (i + 1) * gap - 38
        out.append(f'<line x1="{xa:.1f}" y1="{ny}" x2="{xb:.1f}" y2="{ny}" stroke="#30363d" stroke-width="2" stroke-dasharray="5 6"/>'
                   f'<circle cy="{ny}" r="5" fill="{cols[i]}" opacity=".9"><animate attributeName="cx" values="{xa:.1f};{xb:.1f}" dur="1.4s" begin="{i*0.5:.1f}s" repeatCount="indefinite"/></circle>')
    for i, (title, cap) in enumerate(steps):
        x, c = x0 + i * gap, cols[i]
        words = cap.split(" ")
        l1, l2 = " ".join(words[:len(words)//2 + len(words) % 2]), " ".join(words[len(words)//2 + len(words) % 2:])
        out.append(
            f'<g transform="translate({x:.1f},{ny})">'
            f'<circle r="46" fill="{c}" fill-opacity=".08"><animate attributeName="fill-opacity" values=".06;.22;.06" dur="{n*0.9:.1f}s" begin="{i*0.9:.1f}s" repeatCount="indefinite"/></circle>'
            f'<circle r="34" fill="#0d1117" stroke="{c}" stroke-width="2.5"/>'
            f'<text y="9" text-anchor="middle" fill="{c}" font-size="26" font-weight="800">{i+1}</text></g>'
            f'<text x="{x:.1f}" y="{ny+66}" text-anchor="middle" fill="#f0f6fc" font-size="15.5" font-weight="700">{html.escape(title)}</text>'
            f'<text x="{x:.1f}" y="{ny+86}" text-anchor="middle" fill="#8b949e" font-size="12.5">{html.escape(l1)}</text>'
            f'<text x="{x:.1f}" y="{ny+102}" text-anchor="middle" fill="#8b949e" font-size="12.5">{html.escape(l2)}</text>')
    pw, pg = 296, 14
    px0 = (W - (len(pledges) * pw + (len(pledges) - 1) * pg)) / 2
    for i, (title, sub) in enumerate(pledges):
        x, c = px0 + i * (pw + pg), cols[(i * 2) % 6]
        out.append(
            f'<g transform="translate({x:.1f},238)"><rect width="{pw}" height="70" rx="16" fill="#161b22" stroke="{c}" stroke-opacity=".6"/>'
            f'<rect x="0" y="0" width="5" height="70" rx="2.5" fill="{c}"/>'
            f'<text x="22" y="29" fill="#f0f6fc" font-size="14.5" font-weight="700">{html.escape(title)}</text>'
            f'<text x="22" y="50" fill="#8b949e" font-size="12.5">{html.escape(sub)}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="#0d1117" stroke="#30363d"/>
<text x="{W/2}" y="38" text-anchor="middle" fill="#f0f6fc" font-size="19" font-weight="700">Từ ý tưởng đến sản phẩm chạy thật, cùng AI</text>
{''.join(out)}
</svg>'''


# ---------------------------------------------------------------- streak
def build_streak_svg(total, current, longest, cur_range, long_range, active_days):
    W, H = 900, 200
    cols = [("Tổng đóng góp", total, "năm qua", "#36bcf7", 1.0),
            ("Chuỗi hiện tại", current, cur_range or "chưa có chuỗi đang chạy", "#ffa657", (current / longest) if longest else 0),
            ("Chuỗi dài nhất", longest, long_range or "—", "#7ee787", 1.0)]
    cw = W / 3
    out = []
    for i, (label, val, sub, color, frac) in enumerate(cols):
        cx = cw * i + cw / 2
        circ = 2 * 3.14159 * 46
        out.append(
            f'<g opacity="0"><set attributeName="opacity" to="1" begin="{i*0.2:.1f}s" fill="freeze"/>'
            f'<circle cx="{cx:.1f}" cy="84" r="46" fill="none" stroke="#21262d" stroke-width="7"/>'
            f'<circle cx="{cx:.1f}" cy="84" r="46" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" '
            f'stroke-dasharray="0 {circ:.1f}" transform="rotate(-90 {cx:.1f} 84)">'
            f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{circ*max(frac,0.02):.1f} {circ:.1f}" dur="1.2s" begin="{0.2+i*0.2:.1f}s" fill="freeze"/></circle>'
            f'<text x="{cx:.1f}" y="94" text-anchor="middle" fill="#f0f6fc" font-size="30" font-weight="800">{val}</text>'
            f'<text x="{cx:.1f}" y="156" text-anchor="middle" fill="{color}" font-size="14" font-weight="700">{html.escape(label)}</text>'
            f'<text x="{cx:.1f}" y="176" text-anchor="middle" fill="#8b949e" font-size="12">{html.escape(sub)}</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="#0d1117" stroke="#30363d"/>
{''.join(out)}
<line x1="{cw:.1f}" y1="34" x2="{cw:.1f}" y2="{H-34}" stroke="#21262d"/><line x1="{cw*2:.1f}" y1="34" x2="{cw*2:.1f}" y2="{H-34}" stroke="#21262d"/>
<text x="{W-24}" y="24" text-anchor="end" fill="#6e7681" font-size="11.5">{active_days} ngày có đóng góp</text>
</svg>'''
