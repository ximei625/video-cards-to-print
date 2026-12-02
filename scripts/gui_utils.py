# -*- coding: utf-8 -*-
"""DPI 感知的 Windows GUI 操作工具（抖音/视频号/小红书 PC 端采集通用）。

关键：每个新 Python 进程都必须先调用 setup_dpi()，否则 200% 缩放下坐标在
物理像素与逻辑像素间漂移，点击会系统性偏移。
"""
import ctypes
import ctypes.wintypes as wt
import time

user32 = ctypes.windll.user32


def setup_dpi():
    """设置进程 DPI 感知为 PER_MONITOR_AWARE，必须先用它再截屏/取坐标。"""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            user32.SetProcessDPIAware()
        except Exception:
            pass


def click(x, y, pause=0.2, park=True):
    """按物理屏幕坐标点击；默认点击后把鼠标挪到角落防止 tooltip 撑开布局。"""
    user32.SetCursorPos(int(x), int(y))
    time.sleep(pause)
    user32.mouse_event(2, 0, 0, 0, 0)
    user32.mouse_event(4, 0, 0, 0, 0)
    time.sleep(0.3)
    if park:
        user32.SetCursorPos(2850, 1900)


def key(vk, modifiers=()):
    """按虚拟键。modifiers 取值：'ctrl' / 'alt' / 'shift'。"""
    for m in modifiers:
        user32.keybd_event({"ctrl": 0x11, "alt": 0x12, "shift": 0x10}[m], 0, 0, 0)
    user32.keybd_event(vk, 0, 0, 0)
    user32.keybd_event(vk, 0, 2, 0)
    for m in reversed(modifiers):
        user32.keybd_event({"ctrl": 0x11, "alt": 0x12, "shift": 0x10}[m], 0, 2, 0)


def bring_to_front(hwnd):
    """解除 Windows 前台锁定，把指定窗口调到前台。"""
    user32.keybd_event(0x12, 0, 0, 0)  # Alt down
    user32.SetForegroundWindow(hwnd)
    user32.keybd_event(0x12, 0, 2, 0)  # Alt up
    time.sleep(0.8)


def close_window(hwnd):
    """用 WM_CLOSE 关闭整个窗口（不要点 X， frequently 只关标签）。"""
    user32.PostMessageW(hwnd, 0x0010, 0, 0)


def list_windows(keyword=None, class_filter=()):
    """列举可见窗口，返回 [(hwnd, class, title, (l,t,r,b)), ...]。"""
    out = []
    cb_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def cb(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            cls = ctypes.create_unicode_buffer(256)
            title = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, cls, 256)
            user32.GetWindowTextW(hwnd, title, 256)
            rc = wt.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rc))
            hit_cls = not class_filter or any(k in cls.value for k in class_filter)
            hit_kw = not keyword or keyword in title.value
            if hit_cls and hit_kw:
                out.append((hwnd, cls.value, title.value,
                            (rc.left, rc.top, rc.right, rc.bottom)))
        return True

    user32.EnumWindows(cb_type(cb), 0)
    return out


def screen_size():
    """返回物理屏幕尺寸（DPI 感知后为真实像素）。"""
    return (user32.GetSystemMetrics(0), user32.GetSystemMetrics(1))
