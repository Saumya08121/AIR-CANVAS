print("LOADED ui.py FROM:", __file__)

import cv2
import time
import math
from config import MAX_BRUSH

# -------------------------------------------------
# ANIMATED CURSOR (theme-aware)
# -------------------------------------------------
def draw_animated_cursor(frame, x, y, color):
    t = time.time()

    pulse = int(6 + 3 * abs(math.sin(t * 3)))
    cv2.circle(frame, (x, y), 14 + pulse, color, 2)

    cv2.circle(frame, (x, y), 4, (255, 255, 255), -1)

    for i in range(4):
        angle = t * 2 + i * (math.pi / 2)
        sx = int(x + math.cos(angle) * 18)
        sy = int(y + math.sin(angle) * 18)
        cv2.circle(frame, (sx, sy), 3, color, -1)

# -------------------------------------------------
# COLOR BUTTONS
# -------------------------------------------------
COLORS = [
    (255, 0, 0),
    (0, 255, 0),
    (0, 0, 255),
    (0, 255, 255),
    (203, 192, 255),  # pink
]

def draw_color_buttons(frame, current_color):
    x = 20
    for c in COLORS:
        border = (0,0,0) if c == current_color else (200,200,200)
        cv2.rectangle(frame, (x, 80), (x+50, 130), border, 2)
        cv2.rectangle(frame, (x+4, 84), (x+46, 126), c, -1)
        x += 60

def check_color_selection(x, y):
    if 80 < y < 130:
        idx = (x - 20) // 60
        if 0 <= idx < len(COLORS):
            return COLORS[idx]
    return None

# -------------------------------------------------
# TOOLBAR (theme-aware)
# -------------------------------------------------
def draw_toolbar(frame, theme):
    cv2.rectangle(frame, (0, 0), (640, 70), theme["toolbar"], -1)
    cv2.putText(
        frame,
        "AIR CANVAS",
        (20, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        theme["text"],
        2,
    )

# -------------------------------------------------
# BRUSH SLIDER
# -------------------------------------------------
def draw_brush_slider(frame, brush):
    cv2.rectangle(frame, (610, 100), (620, 420), (180,180,180), 2)
    pos = int(420 - (brush / MAX_BRUSH) * 320)
    cv2.circle(frame, (615, pos), brush, (100,100,100), -1)

    cv2.putText(
        frame,
        str(brush),
        (585, 450),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0,0,0),
        2,
    )

# -------------------------------------------------
# SAVE / LOAD BUTTONS (left of slider)
# -------------------------------------------------
SAVE_BTN = (500, 80, 560, 130)
LOAD_BTN = (570, 80, 630, 130)

def draw_save_load(frame):
    cv2.rectangle(frame, SAVE_BTN[:2], SAVE_BTN[2:], (230,230,230), -1)
    cv2.putText(frame, "SAVE", (508, 115),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,0), 1)

    cv2.rectangle(frame, LOAD_BTN[:2], LOAD_BTN[2:], (230,230,230), -1)
    cv2.putText(frame, "LOAD", (578, 115),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,0), 1)

def check_save_load(x, y):
    if SAVE_BTN[0] < x < SAVE_BTN[2] and SAVE_BTN[1] < y < SAVE_BTN[3]:
        return "SAVE"
    if LOAD_BTN[0] < x < LOAD_BTN[2] and LOAD_BTN[1] < y < LOAD_BTN[3]:
        return "LOAD"
    return None

# -------------------------------------------------
# PIXEL CLOUD (for welcome screen, theme-safe)
# -------------------------------------------------
def draw_pixel_cloud(frame, x, y, s, color):
    t = time.time()
    offset = int(5 * abs((t % 1) - 0.5))
    for i in range(6):
        for j in range(3):
            cv2.rectangle(
                frame,
                (x + i*s, y + j*s - offset),
                (x + i*s + s, y + j*s + s - offset),
                color,
                -1,
            )
# -------------------------------------------------
