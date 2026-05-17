"""
Bunny Hop Script — DirectInput version (works in-game)
=======================================================
WHY THIS ONE WORKS:
  Games like Knives Out use DirectInput / Raw Input and ignore
  "virtual" keypresses. This script uses Windows SendInput with
  hardware scan codes so the game actually sees the SPACE key.

HOW TO USE:
  1. No extra pip install needed (uses built-in ctypes).
  2. RIGHT-CLICK the terminal  -> "Run as Administrator"
  3. Alt-Tab into the game after starting the script.
  4. Hold W  -> auto bunny-hop starts.
  5. F8  -> toggle ON / OFF
  6. F9  -> quit
"""

import ctypes
import ctypes.wintypes as wt
import time

# ── Settings ─────────────────────────────────────────────────────────────
HOP_INTERVAL = 0.58   # seconds between each space press (0.55 – 0.70)
# ─────────────────────────────────────────────────────────────────────────

INPUT_KEYBOARD     = 1
KEYEVENTF_KEYDOWN  = 0x0000
KEYEVENTF_KEYUP    = 0x0002
KEYEVENTF_SCANCODE = 0x0008

# Hardware scan codes
SC_SPACE = 0x39

# Virtual key codes (read-only, not sent to game)
VK_W  = 0x57
VK_F8 = 0x77
VK_F9 = 0x78

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk",         wt.WORD),
        ("wScan",       wt.WORD),
        ("dwFlags",     wt.DWORD),
        ("time",        wt.DWORD),
        ("dwExtraInfo", ctypes.POINTER(wt.ULONG)),
    ]

class _INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("_pad", ctypes.c_byte * 24)]

class INPUT(ctypes.Structure):
    _fields_ = [("type", wt.DWORD), ("_u", _INPUT_UNION)]

SendInput        = ctypes.windll.user32.SendInput
GetAsyncKeyState = ctypes.windll.user32.GetAsyncKeyState

def send_scan(scan_code, key_up=False):
    flags = KEYEVENTF_SCANCODE | (KEYEVENTF_KEYUP if key_up else KEYEVENTF_KEYDOWN)
    inp = INPUT(
        type=INPUT_KEYBOARD,
        _u=_INPUT_UNION(ki=KEYBDINPUT(
            wVk=0, wScan=scan_code, dwFlags=flags, time=0, dwExtraInfo=None
        ))
    )
    SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

def tap_space():
    send_scan(SC_SPACE, key_up=False)
    time.sleep(0.05)
    send_scan(SC_SPACE, key_up=True)

def held(vk):
    return bool(GetAsyncKeyState(vk) & 0x8000)

def main():
    print("=" * 48)
    print("  Knives Out  –  Bunny Hop  (DirectInput)")
    print("=" * 48)
    print("  Hold W  →  auto bunny-hop")
    print("  F8      →  toggle ON / OFF")
    print("  F9      →  quit")
    print(f"  Interval: {HOP_INTERVAL:.2f}s")
    print("=" * 48)
    print("  ENABLED — switch to game now!\n")

    enabled     = True
    f8_prev     = False
    f9_prev     = False

    while True:
        # F9 → quit
        f9 = held(VK_F9)
        if f9 and not f9_prev:
            print("Quitting..."); break
        f9_prev = f9

        # F8 → toggle
        f8 = held(VK_F8)
        if f8 and not f8_prev:
            enabled = not enabled
            print(f"[BunnyHop] {'ENABLED ✓' if enabled else 'DISABLED ✗'}")
        f8_prev = f8

        # Bunny hop while W is held
        if enabled and held(VK_W):
            tap_space()
            deadline = time.perf_counter() + HOP_INTERVAL - 0.05
            while time.perf_counter() < deadline:
                if not held(VK_W):
                    break
                time.sleep(0.01)
        else:
            time.sleep(0.01)

if __name__ == "__main__":
    main()