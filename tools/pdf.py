"""site/lessons/*.html から印刷用PDF（A4・ページ番号つき）を site/pdf/ に作る。

使い方: python3 tools/build.py && python3 tools/pdf.py [slug ...]
slug を指定しなければ全レッスンを作る。
"""
import os, sys, html
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")

FOOT = ('<div style="width:100%;font-size:8px;color:#888;padding:0 14mm;'
        'font-family:\'Noto Sans CJK JP\',sans-serif;display:flex;justify-content:space-between">'
        '<span>{title}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')


def main(slugs):
    src = os.path.join(SITE, "lessons")
    out = os.path.join(SITE, "pdf")
    os.makedirs(out, exist_ok=True)
    if not slugs:
        slugs = sorted(f[:-5] for f in os.listdir(src) if f.endswith(".html"))
    with sync_playwright() as p:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        pg = b.new_page()
        for s in slugs:
            pg.goto("file://" + os.path.join(src, s + ".html"), wait_until="load")
            pg.evaluate("document.fonts.ready")
            title = pg.title().split("｜")[0]
            pg.pdf(path=os.path.join(out, s + ".pdf"), format="A4", print_background=True,
                   prefer_css_page_size=True, display_header_footer=True,
                   header_template="<span></span>",
                   footer_template=FOOT.format(title=html.escape(title)))
            print("pdf", s)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:])
