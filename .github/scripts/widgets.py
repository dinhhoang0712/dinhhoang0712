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
