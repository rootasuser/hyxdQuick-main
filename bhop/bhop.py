import time
import keyboard
import ctypes

# SendInput method - works with DirectInput games
PUL = ctypes.POINTER(ctypes.c_ulong)

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort),
                ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]

class INPUT(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong),
                ("ki", KEYBDINPUT)]

def send_key(vk, flags=0):
    inp = INPUT()
    inp.type = 1
    inp.ki.wVk = vk
    inp.ki.wScan = 0
    inp.ki.dwFlags = flags
    inp.ki.time = 0
    inp.ki.dwExtraInfo = None
    ctypes.windll.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp))

def press(vk):
    send_key(vk, 0)

def release(vk):
    send_key(vk, 2)

VK_SPACE = 0x20
VK_W = 0x57

HOLD_DURATION = 0.3
jumping = False

def on_space(e):
    global jumping
    if jumping:
        return
    if not keyboard.is_pressed('w'):
        return
    
    jumping = True
    e.suppress = True  # Block your real press
    
    # Send our long space hold
    press(VK_W)        # Re-assert W
    press(VK_SPACE)    # Start hold
    time.sleep(HOLD_DURATION)
    release(VK_SPACE)  # Release after duration
    release(VK_W)
    
    jumping = False

print("=== LONG JUMP BOOST (SendInput) ===")
print("Hold W + tap Space")
print("Run as ADMIN. Use Windowed/Borderless mode.")
print("ESC to exit.\n")

keyboard.on_press_key('space', on_space, suppress=True)
keyboard.wait('esc')