"""Xuất bộ nhận diện ra PNG: brand/avatar.png (800x800) và brand/social-preview.png (1280x640).

Chạy tay khi muốn làm mới (cần Microsoft Edge hoặc Chrome):  python .github/scripts/brand.py
Sau đó tự tải lên: GitHub Settings > Profile picture, và repo Settings > Social preview.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extras  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "/usr/bin/google-chrome", "/usr/bin/chromium"]


def render(svg_text, out, w, h):
    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        raise SystemExit("Không tìm thấy Edge/Chrome")
    page = Path(tempfile.mkdtemp()) / "p.html"
    page.write_text(f'<html><body style="margin:0;overflow:hidden;background:#0d1117">{svg_text}</body></html>', encoding="utf-8")
    subprocess.run([browser, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--window-size={w},{h}", "--virtual-time-budget=3000", f"--screenshot={out}", page.as_uri()],
                   check=True, capture_output=True)


if __name__ == "__main__":
    out = ROOT / "brand"
    out.mkdir(exist_ok=True)
    stats = [("13", "repo công khai"), ("60", "chương sách"), ("Claude", "cùng code")]
    jobs = [(extras.build_avatar_svg(800), out / "avatar.png", 800, 800),
            (extras.build_social_svg("Vũ Đình Hoàng", "hoangvd", "Full-stack developer · Backend · AI-assisted", stats), out / "social-preview.png", 1280, 640)]
    for svg, path, w, h in jobs:
        render(svg, str(path), w, h)
        print("wrote", path)
