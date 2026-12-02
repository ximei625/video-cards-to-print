# -*- coding: utf-8 -*-
"""按秒截屏录制窗口区域，供离线逐帧查找结尾总结卡片。

用法示例：
    python record_frames.py --out ./caps --bbox 819 0 2768 1826 --seconds 200
    python record_frames.py --out ./caps --fullscreen --seconds 120 --fps 1

注意：后台运行时若其他应用弹窗抢焦点，录到的可能是错误窗口 —— 回放前必须
抽查首尾帧确认录制对象正确。
"""
import argparse
import os
import sys
import time
from PIL import ImageGrab

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gui_utils import setup_dpi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="帧输出目录")
    ap.add_argument("--seconds", type=float, default=180)
    ap.add_argument("--fps", type=float, default=1.0)
    ap.add_argument("--prefix", default="f")
    ap.add_argument("--fullscreen", action="store_true")
    ap.add_argument("--bbox", nargs=4, type=int, metavar=("L", "T", "R", "B"))
    args = ap.parse_args()
    setup_dpi()
    os.makedirs(args.out, exist_ok=True)
    bbox = None if args.fullscreen or not args.bbox else tuple(args.bbox)
    if bbox is None:
        print("screen size:", ImageGrab.grab().size)
    t0 = time.time()
    i = 0
    while time.time() - t0 < args.seconds:
        im = ImageGrab.grab() if bbox is None else ImageGrab.grab(bbox=bbox)
        im.convert("RGB").save(os.path.join(args.out, "%s%05d.jpg" % (args.prefix, i)), quality=70)
        i += 1
        time.sleep(max(0, 1.0 / args.fps - 0.15))
    print("captured", i, "frames to", args.out)


if __name__ == "__main__":
    main()
