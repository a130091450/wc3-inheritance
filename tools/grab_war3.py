#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 War3 窗口置前并截图。

用法:
  python -I -X utf8 tools/grab_war3.py screenshots/out.png [--crop x,y,w,h]
"""
import ctypes
import ctypes.wintypes as wt
import sys
import time

from PIL import ImageGrab

user32 = ctypes.WinDLL("user32", use_last_error=True)
EnumProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)


def find_war3():
    hits = []

    def cb(hwnd, lparam):
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(hwnd, cls, 64)
        if cls.value == "Warcraft III" and user32.IsWindowVisible(hwnd):
            hits.append(hwnd)
        return True

    user32.EnumWindows(EnumProc(cb), 0)
    return hits[0] if hits else None


def bring_front(hwnd):
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    fg = user32.GetForegroundWindow()
    t1 = user32.GetWindowThreadProcessId(fg, None)
    t2 = user32.GetWindowThreadProcessId(hwnd, None)
    if t1 != t2:
        user32.AttachThreadInput(t1, t2, True)
    user32.SetForegroundWindow(hwnd)
    user32.BringWindowToTop(hwnd)
    if t1 != t2:
        user32.AttachThreadInput(t1, t2, False)
    user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002)  # TOPMOST
    user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, 0x0001 | 0x0002)  # NOTOPMOST


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "screenshots/war3.png"
    crop = None
    if "--crop" in sys.argv:
        crop = tuple(int(v) for v in sys.argv[sys.argv.index("--crop") + 1].split(","))
    hwnd = find_war3()
    if not hwnd:
        print("War3 window not found")
        sys.exit(2)
    if "--nofocus" not in sys.argv:
        bring_front(hwnd)
        time.sleep(1.0)
    r = wt.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    box = (r.left, r.top, r.right, r.bottom)
    img = ImageGrab.grab(bbox=box, all_screens=True)
    if crop:
        x, y, w, h = crop
        img = img.crop((x, y, x + w, y + h))
    img.save(out)
    print("saved", out, img.size, "win", box)


if __name__ == "__main__":
    main()
