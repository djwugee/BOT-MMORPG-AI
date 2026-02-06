# Optimized screen capture using GDI resource reuse
# Original by Frannecklp, optimized by Bolt ⚡

import cv2
import numpy as np
import win32gui, win32ui, win32con, win32api

class ScreenGraber:
    """
    Optimized screen capture class that reuses GDI resources.
    Identified as a bottleneck in the real-time processing loop.
    """
    def __init__(self):
        self.hwin = win32gui.GetDesktopWindow()
        self.hwindc = None
        self.srcdc = None
        self.memdc = None
        self.bmp = None
        self.region = None
        self.target_size = None
        self.width = 0
        self.height = 0
        self.left = 0
        self.top = 0

    def _setup(self, region, target_size):
        # Only re-initialize if region or target_size changed
        if region == self.region and target_size == self.target_size and self.hwindc is not None:
            return

        self.cleanup()
        self.region = region
        self.target_size = target_size

        if region:
            left, top, x2, y2 = region
            width = x2 - left + 1
            height = y2 - top + 1
        else:
            width = win32api.GetSystemMetrics(win32con.SM_CXVIRTUALSCREEN)
            height = win32api.GetSystemMetrics(win32con.SM_CYVIRTUALSCREEN)
            left = win32api.GetSystemMetrics(win32con.SM_XVIRTUALSCREEN)
            top = win32api.GetSystemMetrics(win32con.SM_YVIRTUALSCREEN)

        self.left, self.top = left, top
        self.width, self.height = width, height

        self.hwindc = win32gui.GetWindowDC(self.hwin)
        self.srcdc = win32ui.CreateDCFromHandle(self.hwindc)
        self.memdc = self.srcdc.CreateCompatibleDC()
        self.bmp = win32ui.CreateBitmap()

        if target_size:
            # Create bitmap at target size for hardware-accelerated resizing via StretchBlt
            self.bmp.CreateCompatibleBitmap(self.srcdc, target_size[0], target_size[1])
        else:
            self.bmp.CreateCompatibleBitmap(self.srcdc, width, height)

        self.memdc.SelectObject(self.bmp)

    def grab(self, region=None, target_size=None):
        self._setup(region, target_size)

        if target_size:
            # Perform hardware-accelerated resize during BitBlt
            self.memdc.StretchBlt((0, 0), (target_size[0], target_size[1]),
                                  self.srcdc, (self.left, self.top), (self.width, self.height),
                                  win32con.SRCCOPY)
            w, h = target_size
        else:
            self.memdc.BitBlt((0, 0), (self.width, self.height),
                              self.srcdc, (self.left, self.top),
                              win32con.SRCCOPY)
            w, h = self.width, self.height

        # GetBitmapBits returns bytes, np.frombuffer is faster and more modern than fromstring
        signedIntsArray = self.bmp.GetBitmapBits(True)
        img = np.frombuffer(signedIntsArray, dtype='uint8')
        img.shape = (h, w, 4)

        # Optimized: return BGR directly (drops alpha) to match OpenCV's native format
        # This avoids redundant color space conversions in the main loop
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

    def cleanup(self):
        """Releases GDI resources."""
        if self.srcdc:
            try: self.srcdc.DeleteDC()
            except: pass
            self.srcdc = None
        if self.memdc:
            try: self.memdc.DeleteDC()
            except: pass
            self.memdc = None
        if self.hwindc:
            try: win32gui.ReleaseDC(self.hwin, self.hwindc)
            except: pass
            self.hwindc = None
        if self.bmp:
            try: win32gui.DeleteObject(self.bmp.GetHandle())
            except: pass
            self.bmp = None

    def __del__(self):
        self.cleanup()

_graber = None

def grab_screen(region=None, target_size=None):
    """
    Grabs a screen region and returns it as a BGR numpy array.
    Uses GDI resource caching for performance.

    Args:
        region: (left, top, right, bottom) tuple.
        target_size: (width, height) tuple for hardware-accelerated resizing.
    """
    global _graber
    if _graber is None:
        _graber = ScreenGraber()
    return _graber.grab(region, target_size)
