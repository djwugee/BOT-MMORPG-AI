import ctypes
import struct, time
import numpy as np

# Vjoy adapted to MMORPG-AI
# Optimized for performance by removing test code

CONST_DLL_VJOY = "vJoyInterface.dll"

class vJoy(object):
    def __init__(self, reference = 1):
        self.handle = None
        self.dll = ctypes.CDLL( CONST_DLL_VJOY )
        self.reference = reference
        self.acquired = False

    def open(self):
        if self.dll.AcquireVJD( self.reference ):
            self.acquired = True
            return True
        return False

    def close(self):
        if self.dll.RelinquishVJD( self.reference ):
            self.acquired = False
            return True
        return False

    def generateJoystickPosition(self,
        wThrottle = 0, wRudder = 0, wAileron = 0,
        wAxisX = 16393, wAxisY = 16393, wAxisZ = 16393,
        wAxisXRot = 16393, wAxisYRot = 16393, wAxisZRot = 16393,
        wSlider = 0, wDial = 0, wWheel = 0,
        wAxisVX = 0, wAxisVY = 0, wAxisVZ = 0,
        wAxisVBRX = 0, wAxisVBRY = 0, wAxisVBRZ = 0,
        lButtons = 0, bHats = 0, bHatsEx1 = 0, bHatsEx2 = 0, bHatsEx3 = 0):

        joyPosFormat = "BlllllllllllllllllllIIII"
        pos = struct.pack( joyPosFormat, self.reference, wThrottle, wRudder,
                                   wAileron, wAxisX, wAxisY, wAxisZ, wAxisXRot, wAxisYRot,
                                   wAxisZRot, wSlider, wDial, wWheel, wAxisVX, wAxisVY, wAxisVZ,
                                   wAxisVBRX, wAxisVBRY, wAxisVBRZ, lButtons, bHats, bHatsEx1, bHatsEx2, bHatsEx3 )
        return pos

    def update(self, joystickPosition):
        if self.dll.UpdateVJD( self.reference, joystickPosition ):
            return True
        return False

    def sendButtons( self, bState ):
        joyPosition = self.generateJoystickPosition( lButtons = bState )
        return self.update( joyPosition )

    def setButton( self, index, state ):
        if self.dll.SetBtn( state, self.reference, index ):
            return True
        return False

vj = vJoy()

def setJoy(valueX, valueY, scale):
    xPos = int(valueX*scale)
    yPos = int(valueY*scale)
    joystickPosition = vj.generateJoystickPosition(wAxisX = 16000+xPos, wAxisY = 16000+yPos)
    vj.update(joystickPosition)

def ultimate_release():
    vj.open()
    joystickPosition = vj.generateJoystickPosition()
    vj.update(joystickPosition)
    time.sleep(0.001)
    vj.close()

def gamepad_lt():
    vj.open()
    joystickPosition = vj.generateJoystickPosition(wAxisZ = 32786)
    vj.update(joystickPosition)
    vj.close()

def gamepad_rt():
    vj.open()
    joystickPosition = vj.generateJoystickPosition(wAxisZ = 0)
    vj.update(joystickPosition)
    vj.close()

def game_lx_left():
    vj.open()
    scale = 16393.0
    setJoy(-1, 0, scale)
    vj.close()

def game_lx_right():
    vj.open()
    scale = 16393.0
    setJoy(1, 0, scale)
    vj.close()

def game_ly_up():
    vj.open()
    scale = 16393.0
    setJoy(0, -1, scale)
    vj.close()

def game_ly_down():
    vj.open()
    scale = 16393.0
    setJoy(0, 1, scale)
    vj.close()

def look_rx_left():
    vj.open()
    joystickPosition = vj.generateJoystickPosition(wAxisXRot = 0)
    vj.update(joystickPosition)
    vj.close()

def look_rx_right():
    vj.open()
    joystickPosition = vj.generateJoystickPosition(wAxisXRot = 32786)
    vj.update(joystickPosition)
    vj.close()

def look_ry_up():
    vj.open()
    joystickPosition = vj.generateJoystickPosition(wAxisYRot = 0)
    vj.update(joystickPosition)
    vj.close()

def look_ry_down():
    vj.open()
    joystickPosition = vj.generateJoystickPosition(wAxisYRot = 32786)
    vj.update(joystickPosition)
    vj.close()

def throttle_max():
    vj.open()
    joystickPosition = vj.generateJoystickPosition(wAxisZRot = 32786)
    vj.update(joystickPosition)
    vj.close()

def throttle_min():
    vj.open()
    joystickPosition = vj.generateJoystickPosition(wAxisZRot = 0)
    vj.update(joystickPosition)
    vj.close()

def button_A():
    vj.open()
    btn = 1
    vj.sendButtons(btn)
    time.sleep(0.25)
    vj.sendButtons(0)
    vj.close()

def button_B():
    vj.open()
    btn = 2
    vj.sendButtons(btn)
    time.sleep(0.25)
    vj.sendButtons(0)
    vj.close()

def button_X():
    vj.open()
    btn = 4
    vj.sendButtons(btn)
    time.sleep(0.25)
    vj.sendButtons(0)
    vj.close()

def button_Y():
    vj.open()
    btn = 8
    vj.sendButtons(btn)
    time.sleep(0.25)
    vj.sendButtons(0)
    vj.close()
