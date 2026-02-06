import ctypes
import platform
import structlog
from typing import List
from bot_mmorpg.config import config

logger = structlog.get_logger(__name__)

# Direct inputs scan codes
# http://www.gamespp.com/directx/directInputKeyboardScanCodes.html
KEY_W = 0x11
KEY_A = 0x1E
KEY_S = 0x1F
KEY_D = 0x20

KEY_NP_2 = 0x50
KEY_NP_4 = 0x4B
KEY_NP_6 = 0x4D
KEY_NP_8 = 0x48

# Windows-specific C struct redefinitions
if platform.system() == "Windows":
    import win32api as wapi

    PUL = ctypes.POINTER(ctypes.c_ulong)

    class KeyBdInput(ctypes.Structure):
        _fields_ = [
            ("wVk", ctypes.c_ushort),
            ("wScan", ctypes.c_ushort),
            ("dwFlags", ctypes.c_ulong),
            ("time", ctypes.c_ulong),
            ("dwExtraInfo", PUL),
        ]

    class HardwareInput(ctypes.Structure):
        _fields_ = [
            ("uMsg", ctypes.c_ulong),
            ("wParamL", ctypes.c_short),
            ("wParamH", ctypes.c_ushort),
        ]

    class MouseInput(ctypes.Structure):
        _fields_ = [
            ("dx", ctypes.c_long),
            ("dy", ctypes.c_long),
            ("mouseData", ctypes.c_ulong),
            ("dwFlags", ctypes.c_ulong),
            ("time", ctypes.c_ulong),
            ("dwExtraInfo", PUL),
        ]

    class Input_I(ctypes.Union):
        _fields_ = [("ki", KeyBdInput), ("mi", MouseInput), ("hi", HardwareInput)]

    class Input(ctypes.Structure):
        _fields_ = [("type", ctypes.c_ulong), ("ii", Input_I)]

    SendInput = ctypes.windll.user32.SendInput
else:
    wapi = None
    SendInput = None


def press_key(hex_key_code: int) -> None:
    """Simulates pressing a key."""
    if platform.system() != "Windows":
        logger.debug("press_key only supported on Windows", key=hex(hex_key_code))
        return

    extra = ctypes.c_ulong(0)
    ii_ = Input_I()
    ii_.ki = KeyBdInput(0, hex_key_code, 0x0008, 0, ctypes.pointer(extra))
    x = Input(ctypes.c_ulong(1), ii_)
    SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))


def release_key(hex_key_code: int) -> None:
    """Simulates releasing a key."""
    if platform.system() != "Windows":
        logger.debug("release_key only supported on Windows", key=hex(hex_key_code))
        return

    extra = ctypes.c_ulong(0)
    ii_ = Input_I()
    ii_.ki = KeyBdInput(0, hex_key_code, 0x0008 | 0x0002, 0, ctypes.pointer(extra))
    x = Input(ctypes.c_ulong(1), ii_)
    SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))


# List of keys to check for current state
KEY_LIST = ["\b"] + list("ABCDEFGHIJKLMNOPQRSTUVWXYZ 123456789,.'£$/\\")


def key_check() -> List[str]:
    """Checks which keys are currently pressed."""
    if platform.system() != "Windows" or wapi is None:
        return []

    keys = []
    for key in KEY_LIST:
        if wapi.GetAsyncKeyState(ord(key)):
            keys.append(key)
    return keys
