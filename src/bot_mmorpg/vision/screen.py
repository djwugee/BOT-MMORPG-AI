import cv2
import numpy as np
import structlog
from typing import Optional, Tuple
from bot_mmorpg.config import config

# Only import Windows-specific libraries if on Windows
import platform

if platform.system() == "Windows":
    import win32gui
    import win32ui
    import win32con
    import win32api
else:
    # Placeholders for non-Windows environments to allow import/type checking
    win32gui = win32ui = win32con = win32api = None

logger = structlog.get_logger(__name__)


def grab_screen(region: Optional[Tuple[int, int, int, int]] = None) -> np.ndarray:
    """
    Grabs a screenshot of the specified region or the whole screen.
    Returns a numpy array in RGB format.
    """
    if platform.system() != "Windows":
        logger.warning("grab_screen is only supported on Windows. Returning dummy image.")
        return np.zeros((config.game.height, config.game.width, 3), dtype=np.uint8)

    try:
        hwin = win32gui.GetDesktopWindow()

        if region:
            left, top, x2, y2 = region
            width = x2 - left + 1
            height = y2 - top + 1
        else:
            width = win32api.GetSystemMetrics(win32con.SM_CXVIRTUALSCREEN)
            height = win32api.GetSystemMetrics(win32con.SM_CYVIRTUALSCREEN)
            left = win32api.GetSystemMetrics(win32con.SM_XVIRTUALSCREEN)
            top = win32api.GetSystemMetrics(win32con.SM_YVIRTUALSCREEN)

        hwindc = win32gui.GetWindowDC(hwin)
        srcdc = win32ui.CreateDCFromHandle(hwindc)
        memdc = srcdc.CreateCompatibleDC()
        bmp = win32ui.CreateBitmap()
        bmp.CreateCompatibleBitmap(srcdc, width, height)
        memdc.SelectObject(bmp)
        memdc.BitBlt((0, 0), (width, height), srcdc, (left, top), win32con.SRCCOPY)

        signed_ints_array = bmp.GetBitmapBits(True)
        # Using np.frombuffer instead of the deprecated np.fromstring
        img = np.frombuffer(signed_ints_array, dtype="uint8")
        img.shape = (height, width, 4)

        srcdc.DeleteDC()
        memdc.DeleteDC()
        win32gui.ReleaseDC(hwin, hwindc)
        win32gui.DeleteObject(bmp.GetHandle())

        # Convert from BGRA to RGB
        return cv2.cvtColor(img, cv2.COLOR_BGRA2RGB)
    except Exception:
        logger.exception("Failed to grab screen")
        # Return a black image of the configured size as fallback
        return np.zeros((config.game.height, config.game.width, 3), dtype=np.uint8)
