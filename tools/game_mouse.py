#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""DPI 感知的 War3 鼠标操作。

用法（坐标 = 截图像素坐标，原点与窗口左上角对齐）:
  python -I -X utf8 tools/game_mouse.py hover 700 640
  python -I -X utf8 tools/game_mouse.py click 770 494
  python -I -X utf8 tools/game_mouse.py shot screenshots/x.png
"""
import ctypes
import ctypes.wintypes as wt
import sys
import time

# 让本进程按物理像素工作（Per-Monitor DPI aware），截图坐标 == 屏幕坐标
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    ctypes.windll.user32.SetProcessDPIAware()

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


def rect_of(hwnd):
    r = wt.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    return r.left, r.top, r.right, r.bottom


def focus(hwnd):
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.25)


def main():
    hwnd = find_war3()
    if not hwnd:
        print("War3 window not found")
        sys.exit(2)
    l, t, r, b = rect_of(hwnd)
    cmd = sys.argv[1]
    if cmd in ("hover", "click"):
        x, y = int(sys.argv[2]), int(sys.argv[3])
        focus(hwnd)
        user32.SetCursorPos(l + x, t + y)
        time.sleep(0.15)
        for _ in range(3):
            user32.mouse_event(0x0001, 1, 0, 0, 0)
            time.sleep(0.05)
        user32.mouse_event(0x0001, -3, 0, 0, 0)
        if cmd == "click":
            time.sleep(0.1)
            user32.mouse_event(0x0002, 0, 0, 0, 0)
            time.sleep(0.06)
            user32.mouse_event(0x0004, 0, 0, 0, 0)
            print("click", l + x, t + y)
        else:
            time.sleep(1.0)
            print("hover", l + x, t + y)
    elif cmd == "shot":
        out = sys.argv[2] if len(sys.argv) > 2 else "screenshots/war3.png"
        img = ImageGrab.grab(bbox=(l, t, r, b), all_screens=True)
        img.save(out)
        print("saved", out, img.size, "win", (l, t, r, b))
    else:
        print("unknown cmd")
        sys.exit(1)


if __name__ == "__main__":
    main()
