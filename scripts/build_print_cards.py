# -*- coding: utf-8 -*-
"""把逐字转写好的 JSON 数据渲染成黑白 A4 打印卡片 PDF + HTML。

JSON 格式：
{
  "cards": [
    {"title": "坐地铁", "lines": [["English sentence.", "中文翻译"], ...]},
    ...
  ]
}

用法：
    python build_print_cards.py --data cards_data.json --title "场景英语卡片" \
        --out ./交付 --per-page 12 --cols 4 --rows 3 --orientation landscape

黑白打印设计：不靠颜色区分信息，用字号/字重/线型/留白分层；虚线裁切框；
按每张卡的句子数自动缩放字号，防止长卡溢出。
"""
import argparse
import html
import json
import os
import asyncio

CSS_TEMPLATE = """
@page { size: A4 @ORIENT@; margin: 0; }
* { margin:0; padding:0; box-sizing:border-box; -webkit-print-color-adjust:exact; }
body { font-family: "Microsoft YaHei","PingFang SC",sans-serif; color:#000; }
.page { width:@PAGEW@mm; height:@PAGEH@mm; padding:7mm; page-break-after:always;
        display:grid; grid-template-columns:repeat(@COLS@,1fr);
        grid-template-rows:repeat(@ROWS@,1fr); gap:3.2mm; }
.card { border:1px dashed #555; border-radius:2mm; padding:2mm 2.4mm 1.5mm;
        display:flex; flex-direction:column; overflow:hidden; page-break-inside:avoid; }
.head { display:flex; align-items:baseline; gap:1.8mm;
        border-bottom:0.9mm solid #000; padding-bottom:1.2mm; margin-bottom:1.4mm; }
.num { font-size:7pt; font-weight:700; border:0.4mm solid #000;
       border-radius:1mm; padding:0 1mm; }
.title { font-size:12.5pt; font-weight:900; letter-spacing:0.3mm; }
.body { flex:1; overflow:hidden; }
.pair { margin-bottom:0.8mm; }
.en { font-weight:700; }
.cn { font-weight:400; color:#222; }
"""


def esc(s):
    return html.escape(str(s), quote=False)


def make_card(idx, card):
    n = len(card["lines"])
    if n <= 6:
        fs, lh = "8.0pt", "1.35"
    elif n == 7:
        fs, lh = "7.2pt", "1.3"
    elif n == 8:
        fs, lh = "6.6pt", "1.28"
    else:
        fs, lh = "5.9pt", "1.26"
    pairs = "".join(
        '<div class="pair"><div class="en">%s</div><div class="cn">%s</div></div>'
        % (esc(en), esc(cn)) for en, cn in card["lines"]
    )
    return ('<div class="card"><div class="head"><span class="num">%02d</span>'
            '<span class="title">%s</span></div>'
            '<div class="body" style="font-size:%s;line-height:%s">%s</div></div>'
            % (idx + 1, esc(card["title"]), fs, lh, pairs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="场景卡片")
    ap.add_argument("--per-page", type=int, default=12)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--rows", type=int, default=3)
    ap.add_argument("--orientation", choices=["landscape", "portrait"], default="landscape")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    cards = json.load(open(args.data, encoding="utf-8"))["cards"]
    pages = [cards[i:i + args.per_page] for i in range(0, len(cards), args.per_page)]
    body, no = [], 0
    for pg in pages:
        cells = []
        for c in pg:
            cells.append(make_card(no, c))
            no += 1
        body.append('<div class="page">%s</div>' % "".join(cells))

    page_w, page_h = (297, 210) if args.orientation == "landscape" else (210, 297)
    css = (CSS_TEMPLATE.replace("@ORIENT@", args.orientation)
           .replace("@PAGEW@", str(page_w)).replace("@PAGEH@", str(page_h))
           .replace("@COLS@", str(args.cols)).replace("@ROWS@", str(args.rows)))
    doc = ("<!DOCTYPE html><html><head><meta charset='utf-8'><style>" + css +
           "</style></head><body>" + "".join(body) + "</body></html>")
    stem = os.path.join(args.out, args.title + "-%d卡%d页A4" % (len(cards), len(pages)))
    html_path, pdf_path = stem + ".html", stem + ".pdf"
    open(html_path, "w", encoding="utf-8").write(doc)

    async def render():
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            browser = await p.chromium.launch(channel="chrome")
            page = await browser.new_page()
            await page.goto("file:///" + html_path.replace("\\", "/"))
            await page.pdf(path=pdf_path, format="A4",
                           landscape=(args.orientation == "landscape"),
                           print_background=True,
                           margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
            await browser.close()

    asyncio.run(render())
    print("cards:", len(cards), "pages:", len(pages))
    print("HTML:", html_path)
    print("PDF :", pdf_path)


if __name__ == "__main__":
    main()
