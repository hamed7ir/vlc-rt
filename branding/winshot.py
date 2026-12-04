# VLC RT branding: screenshots of one program's own windows only (never the desktop: the server is a shared, live
# session). PrintWindow with PW_RENDERFULLCONTENT (Direct3D video included), title bar cropped off on request.
#   import winshot; hwnds = winshot.windows(pid); winshot.shot(hwnd, 'out.png', crop_title=True)
import ctypes, ctypes.wintypes as W, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import icotool

u32 = ctypes.WinDLL('user32', use_last_error=True)
g32 = ctypes.WinDLL('gdi32', use_last_error=True)
PW_RENDERFULLCONTENT = 2
EnumProc = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [('biSize', W.DWORD), ('biWidth', W.LONG), ('biHeight', W.LONG), ('biPlanes', W.WORD),
                ('biBitCount', W.WORD), ('biCompression', W.DWORD), ('biSizeImage', W.DWORD),
                ('biXPelsPerMeter', W.LONG), ('biYPelsPerMeter', W.LONG), ('biClrUsed', W.DWORD),
                ('biClrImportant', W.DWORD)]


def windows(pid, visible=True):
    """top-level windows of process pid: [(hwnd, title, class, (l, t, r, b))]"""
    out = []

    def cb(h, _):
        p = W.DWORD()
        u32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and (not visible or u32.IsWindowVisible(h)):
            t = ctypes.create_unicode_buffer(512)
            u32.GetWindowTextW(h, t, 512)
            c = ctypes.create_unicode_buffer(256)
            u32.GetClassNameW(h, c, 256)
            r = W.RECT()
            u32.GetWindowRect(h, ctypes.byref(r))
            out.append((h, t.value, c.value, (r.left, r.top, r.right, r.bottom)))
        return True
    u32.EnumWindows(EnumProc(cb), 0)
    return out


def wait_window(pid, title_part='', timeout=30):
    end = time.time() + timeout
    while time.time() < end:
        for w in windows(pid):
            if title_part in w[1] and (w[3][2] - w[3][0]) > 100:
                return w
        time.sleep(0.3)
    return None


def shot(hwnd, path, crop_title=False):
    r = W.RECT()
    u32.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    sdc = u32.GetDC(None)
    dc = g32.CreateCompatibleDC(sdc)
    bmi = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    bits = ctypes.c_void_p()
    dib = g32.CreateDIBSection(sdc, ctypes.byref(bmi), 0, ctypes.byref(bits), None, 0)
    old = g32.SelectObject(dc, dib)
    ok = u32.PrintWindow(hwnd, dc, PW_RENDERFULLCONTENT)
    raw = ctypes.string_at(bits, w * h * 4)
    g32.SelectObject(dc, old)
    g32.DeleteObject(dib)
    g32.DeleteDC(dc)
    u32.ReleaseDC(None, sdc)
    if not ok:
        raise OSError('PrintWindow failed')
    # the client area: everything below the title bar (and inside the frame) when crop_title
    x0, y0, x1, y1 = 0, 0, w, h
    if crop_title:
        cr = W.RECT()
        u32.GetClientRect(hwnd, ctypes.byref(cr))
        pt = W.POINT(0, 0)
        u32.ClientToScreen(hwnd, ctypes.byref(pt))
        x0, y0 = pt.x - r.left, pt.y - r.top
        x1, y1 = x0 + cr.right, y0 + cr.bottom
    rgba = bytearray()
    for y in range(y0, y1):
        row = raw[(y * w + x0) * 4:(y * w + x1) * 4]
        for i in range(0, len(row), 4):
            rgba += bytes((row[i + 2], row[i + 1], row[i], 255))
    icotool.write_png(path, x1 - x0, y1 - y0, bytes(rgba))
    return x1 - x0, y1 - y0
