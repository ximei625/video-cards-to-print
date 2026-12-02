# -*- coding: utf-8 -*-
"""从录屏帧里定位“白色半透明总结卡片”，生成审阅拼图和高分辨率裁剪。

原理：总结卡片是白色半透明面板，中心区灰度均值显著高于普通画面。
视频号实测：卡片帧 0.69–0.80，普通画面 <0.55；阈值 0.62 可用。
但明亮场景（雪地/白墙/天空）会误报，必须逐张人工确认。

用法：
    python detect_cards.py --frames ./caps --out ./review --threshold 0.62
输出：
    review/candidates.json  候选组（帧范围、最佳帧、亮度）
    review/review_0.png...  每组一行（缩略面板 + 标题行）供视觉审阅
    review/hires/<best>.png 高分辨率面板裁剪，供逐字转写
"""
import argparse
import glob
import json
import os
from PIL import Image, ImageDraw

# 面板裁剪框（相对录制 bbox 的坐标；不同平台/窗口尺寸需按实际截图调整）
PANEL = (460, 250, 1500, 1200)
PANEL_HIRES = (420, 120, 1560, 1600)
CENTER = (500, 280, 1460, 1180)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--threshold", type=float, default=0.62)
    ap.add_argument("--min-group", type=int, default=1)
    ap.add_argument("--per-sheet", type=int, default=5)
    args = ap.parse_args()
    os.makedirs(os.path.join(args.out, "hires"), exist_ok=True)

    files = sorted(glob.glob(os.path.join(args.frames, "f*.jpg")) +
                   glob.glob(os.path.join(args.frames, "g*.jpg")) +
                   glob.glob(os.path.join(args.frames, "h*.jpg")))
    if not files:
        raise SystemExit("no frames found")
    vals = {}
    for fp in files:
        im = Image.open(fp).convert("L")
        c = im.crop(CENTER)
        vals[os.path.basename(fp)] = sum(c.getdata()) / (c.width * c.height) / 255.0

    names = sorted(vals.keys())
    groups, cur = [], None
    for n in names:
        if vals[n] > args.threshold:
            if cur is None:
                cur = [n, n, [n]]
            else:
                cur[1] = n
                cur[2].append(n)
        else:
            if cur and len(cur[2]) >= args.min_group:
                groups.append(cur)
            cur = None
    if cur and len(cur[2]) >= args.min_group:
        groups.append(cur)

    cands = []
    for g in groups:
        best = max(g[2], key=lambda x: vals[x])
        cands.append({"first": g[0], "last": g[1], "n": len(g[2]),
                      "best": best, "brightness": round(vals[best], 3)})
    json.dump(cands, open(os.path.join(args.out, "candidates.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    hires_dir = os.path.join(args.out, "hires")
    for i, c in enumerate(cands):
        im = Image.open(os.path.join(args.frames, c["best"]))
        im.crop(PANEL_HIRES).save(os.path.join(hires_dir, c["best"].replace(".jpg", ".png")))

    # 审阅拼图：每行 = 面板缩略 + 标题行 + 帧号
    for si in range(0, len(cands), args.per_sheet):
        chunk = cands[si:si + args.per_sheet]
        sheet = Image.new("RGB", (1300, 5 * 270), "white")
        d = ImageDraw.Draw(sheet)
        for ri, c in enumerate(chunk):
            y = ri * 270
            im = Image.open(os.path.join(args.frames, c["best"]))
            panel = im.crop(PANEL).resize((520, 475))
            title = im.crop((420, 1500, 1900, 1640)).resize((780, 98))
            sheet.paste(panel, (0, y))
            sheet.paste(title, (520, y + 40))
            d.text((530, y + 150), c["best"] + "  b=%.3f" % c["brightness"], fill="red")
        sheet.save(os.path.join(args.out, "review_%d.png" % (si // args.per_sheet)))

    print("groups:", len(cands))
    for c in cands:
        print(c["best"], c["brightness"], "n=", c["n"])


if __name__ == "__main__":
    main()
