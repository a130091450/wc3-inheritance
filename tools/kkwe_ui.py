#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""KKWE 编辑器窗口自动化（绕过焦点问题，用 WM_COMMAND + 对话框控件）。

用法:
  python -I -X utf8 tools/kkwe_ui.py open  <w3x路径>
  python -I -X utf8 tools/kkwe_ui.py close
  python -I -X utf8 tools/kkwe_ui.py save
  python -I -X utf8 tools/kkwe_ui.py state
"""
import ctypes
import ctypes.wintypes as wt
import sys
import time

u = ctypes.WinDLL("user32", use_last_error=True)
EV = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

WM_COMMAND = 0x0111
BM_CLICK = 0x00F5
WM_SETTEXT = 0x000C
WM_GETTEXT = 0x000D


def pids():
    import subprocess
    ps = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Get-Process | Where-Object {$_.ProcessName -match 'KKWE|WorldEdit'} | ForEach-Object { $_.Id }"],
        capture_output=True, text=True)
    return [int(x) for x in ps.stdout.split() if x.strip().isdigit()]


def windows(title=None):
    out = []

    def cb(h, l):
        p = wt.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(p))
        if u.IsWindowVisible(h):
            n = u.GetWindowTextLengthW(h)
            b = ctypes.create_unicode_buffer(n + 2)
            u.GetWindowTextW(h, b, n + 2)
            if b.value and (title is None or b.value == title):
                out.append((h, b.value, p.value))
        return True

    u.EnumWindows(EV(cb), 0)
    return out


def main_window():
    for h, t, p in windows():
        if t == "KKWE" or t.startswith("KKWE - ["):
            return h, t
    return None, None


def wait_forever(cond, timeout=40):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if cond():
            return True
        time.sleep(0.4)
    return False


def open_map(path):
    h, t = main_window()
    if not h:
        print("editor not running")
        return 1
    u.ShowWindow(h, 9)
    u.PostMessageW(h, WM_COMMAND, 64188, 0)  # 打开地图
    if not wait_forever(lambda: any(x[1] == "打开" for x in windows()), 15):
        print("open dialog not found")
        return 2
    d = [x[0] for x in windows("打开")][0]
    edit = [0]
    btn = [0]

    def cb(w, l):
        c = ctypes.create_unicode_buffer(64)
        u.GetClassNameW(w, c, 64)
        n = u.GetWindowTextLengthW(w)
        b = ctypes.create_unicode_buffer(n + 2)
        u.GetWindowTextW(w, b, n + 2)
        if c.value == "Edit" and not edit[0]:
            edit[0] = w
        if c.value == "Button" and "打开" in b.value and not btn[0]:
            btn[0] = w
        return True

    u.EnumChildWindows(d, EV(cb), 0)
    u.SendMessageW(edit[0], WM_SETTEXT, 0, ctypes.c_wchar_p(path))
    time.sleep(0.4)
    u.SendMessageW(btn[0], BM_CLICK, 0, 0)
    time.sleep(12)
    # 结果：标题带地图路径 = 成功；出现「错误」弹窗 = 失败
    err = [x for x in windows("错误")]
    if err:
        hh = err[0][0]
        msg = []
        def cb2(w, l):
            c = ctypes.create_unicode_buffer(64)
            u.GetClassNameW(w, c, 64)
            n = u.GetWindowTextLengthW(w)
            b = ctypes.create_unicode_buffer(2048)
            u.GetWindowTextW(w, b, 2048)
            if c.value == "Static" and b.value:
                msg.append(b.value)
            return True
        u.EnumChildWindows(hh, EV(cb2), 0)
        print("ERROR DIALOG:", " | ".join(msg))
        u.PostMessageW(hh, 0x0010, 0, 0)
        return 3
    h2, t2 = main_window()
    print("title:", t2)
    return 0 if t2 and t2.startswith("KKWE - [") else 4


def send_cmd(cmd):
    h, t = main_window()
    if not h:
        print("editor not running")
        return 1
    u.PostMessageW(h, WM_COMMAND, cmd, 0)
    time.sleep(3)
    print("sent", cmd, "title:", main_window()[1])
    return 0


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd = sys.argv[1]
    if cmd == "open":
        return open_map(sys.argv[2])
    if cmd == "close":
        return send_cmd(64189)
    if cmd == "save":
        return send_cmd(4)
    if cmd == "state":
        print(main_window(), windows("错误"), windows("打开"))
        return 0
    print("unknown", cmd)
    return 1


if __name__ == "__main__":
    sys.exit(main())
