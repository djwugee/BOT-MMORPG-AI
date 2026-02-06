import ctypes
import struct
import platform
import structlog
from bot_mmorpg.config import config

logger = structlog.get_logger(__name__)

CONST_DLL_VJOY = "vJoyInterface.dll"


class VJoy:
    def __init__(self, reference: int = 1):
        self.reference = reference
        self.acquired = False
        self.dll = None
        if platform.system() == "Windows":
            try:
                self.dll = ctypes.CDLL(CONST_DLL_VJOY)
            except Exception as e:
                logger.error("Failed to load vJoyInterface.dll", error=str(e))

    def open(self) -> bool:
        if self.dll and self.dll.AcquireVJD(self.reference):
            self.acquired = True
            return True
        return False

    def close(self) -> bool:
        if self.dll and self.dll.RelinquishVJD(self.reference):
            self.acquired = False
            return True
        return False

    def update(self, joystick_position) -> bool:
        if self.dll and self.dll.UpdateVJD(self.reference, joystick_position):
            return True
        return False

    def generate_joystick_position(
        self,
        wThrottle=0,
        wRudder=0,
        wAileron=0,
        wAxisX=16393,
        wAxisY=16393,
        wAxisZ=16393,
        wAxisXRot=16393,
        wAxisYRot=16393,
        wAxisZRot=16393,
        wSlider=0,
        wDial=0,
        wWheel=0,
        wAxisVX=0,
        wAxisVY=0,
        wAxisVZ=0,
        wAxisVBRX=0,
        wAxisVBRY=0,
        wAxisVBRZ=0,
        lButtons=0,
        bHats=0,
        bHatsEx1=0,
        bHatsEx2=0,
        bHatsEx3=0,
    ):
        joy_pos_format = "BlllllllllllllllllllIIII"
        pos = struct.pack(
            joy_pos_format,
            self.reference,
            wThrottle,
            wRudder,
            wAileron,
            wAxisX,
            wAxisY,
            wAxisZ,
            wAxisXRot,
            wAxisYRot,
            wAxisZRot,
            wSlider,
            wDial,
            wWheel,
            wAxisVX,
            wAxisVY,
            wAxisVZ,
            wAxisVBRX,
            wAxisVBRY,
            wAxisVBRZ,
            lButtons,
            bHats,
            bHatsEx1,
            bHatsEx2,
            bHatsEx3,
        )
        return pos

    def send_buttons(self, b_state: int) -> bool:
        joy_position = self.generate_joystick_position(lButtons=b_state)
        return self.update(joy_position)


vj = VJoy()


def set_joy(value_x: float, value_y: float, scale: float):
    x_pos = int(value_x * scale)
    y_pos = int(value_y * scale)
    joystick_position = vj.generate_joystick_position(wAxisX=16000 + x_pos, wAxisY=16000 + y_pos)
    vj.update(joystick_position)


def gamepad_lt():
    vj.open()
    vj.update(vj.generate_joystick_position(wAxisZ=32786))
    vj.close()


def gamepad_rt():
    vj.open()
    vj.update(vj.generate_joystick_position(wAxisZ=0))
    vj.close()


def game_lx_left():
    vj.open()
    set_joy(-1, 0, 16393.0)
    vj.close()


def game_lx_right():
    vj.open()
    set_joy(1, 0, 16393.0)
    vj.close()


def game_ly_up():
    vj.open()
    set_joy(0, -1, 16393.0)
    vj.close()


def game_ly_down():
    vj.open()
    set_joy(0, 1, 16393.0)
    vj.close()


def look_rx_left():
    vj.open()
    vj.update(vj.generate_joystick_position(wAxisXRot=0))
    vj.close()


def look_rx_right():
    vj.open()
    vj.update(vj.generate_joystick_position(wAxisXRot=32786))
    vj.close()


def look_ry_up():
    vj.open()
    vj.update(vj.generate_joystick_position(wAxisYRot=0))
    vj.close()


def look_ry_down():
    vj.open()
    vj.update(vj.generate_joystick_position(wAxisYRot=32786))
    vj.close()


def button_a():
    vj.open()
    vj.send_buttons(1)
    vj.close()


def button_b():
    vj.open()
    vj.send_buttons(2)
    vj.close()


def button_x():
    vj.open()
    vj.send_buttons(4)
    vj.close()


def button_y():
    vj.open()
    vj.send_buttons(8)
    vj.close()
