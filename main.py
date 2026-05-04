import cv2
import numpy as np
import time
import os

from camera import init_camera, get_frame
from handtracking import get_landmarks, mp_draw, mp_hands
from gestures import fingers_up, is_fist, thumb_index_touch
from canvas_utils import (
    draw_normal,
    draw_neon,
    draw_dotted,
    draw_pixel,
    erase,
    clear,
)
from ui import (
    draw_toolbar,
    draw_color_buttons,
    draw_brush_slider,
    check_color_selection,
    draw_save_load,
    check_save_load,
    draw_animated_cursor,
)
from screens import welcome_screen
from gallery import draw_gallery, list_drawings
from config import *
from themes import THEMES

# ---------------- SETUP ----------------
cap = init_camera()
canvas = np.zeros((CANVAS_H, CANVAS_W, 3), dtype=np.uint8)
os.makedirs("drawings", exist_ok=True)

state = "WELCOME"   # WELCOME | DRAW | GALLERY

prev = None
brush_thickness = DEFAULT_BRUSH
current_color = (203, 192, 255)
last_clear_time = 0
selected_index = 0

# Brush system
brush_types = ["NORMAL", "NEON", "DOTTED", "PIXEL"]
brush_index = 0
last_brush_switch = 0

# Theme system
theme_index = 0
current_theme = THEMES[theme_index]
last_theme_switch = 0

# ---------------- MAIN LOOP ----------------
while True:
    frame = get_frame(cap)
    if frame is None:
        break

    h, w, _ = frame.shape
    lm, hand = get_landmarks(frame)

    # ================= WELCOME =================
    if state == "WELCOME":
        welcome_screen(frame, current_theme)
        if lm:
            state = "DRAW"

    # ================= DRAW =================
    elif state == "DRAW":
        # background
        frame[:] = current_theme["bg"]

        draw_toolbar(frame, current_theme)
        draw_color_buttons(frame, current_color)
        draw_save_load(frame)
        draw_brush_slider(frame, brush_thickness)

        # labels
        cv2.putText(
            frame,
            f"Brush: {brush_types[brush_index]}",
            (20, 460),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            current_theme["text"],
            2,
        )
        cv2.putText(
            frame,
            f"Theme: {current_theme['name']}",
            (450, 460),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            current_theme["text"],
            2,
        )

        if lm:
            mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)
            x, y = int(lm[8].x * w), int(lm[8].y * h)
            iu, mu, ru, pu = fingers_up(lm)

            # animated cursor
            draw_animated_cursor(frame, x, y, current_theme["cursor"])

            # ---- Theme switch (3 fingers) ----
            if iu and mu and ru and not pu:
                if time.time() - last_theme_switch > 0.5:
                    theme_index = (theme_index + 1) % len(THEMES)
                    current_theme = THEMES[theme_index]
                    last_theme_switch = time.time()
                prev = None

            # ---- Brush switch (index + middle) ----
            if iu and mu and not ru and not pu:
                if time.time() - last_brush_switch > 0.4:
                    brush_index = (brush_index + 1) % len(brush_types)
                    last_brush_switch = time.time()
                prev = None

            # ---- Color selection ----
            selected = check_color_selection(x, y)
            if selected is not None:
                current_color = selected
                prev = None

            # ---- Save / Load ----
            action = check_save_load(x, y)
            if action == "SAVE" and thumb_index_touch(lm, w, h):
                cv2.imwrite(f"drawings/canvas_{int(time.time())}.png", canvas)
                prev = None
            elif action == "LOAD" and thumb_index_touch(lm, w, h):
                state = "GALLERY"
                prev = None

            # ---- Brush thickness slider ----
            if 100 < y < 420 and 610 < x < 630:
                brush_thickness = max(
                    1, min(MAX_BRUSH, int((420 - y) / 10))
                )

            # ---- Clear canvas (fist) ----
            if is_fist(lm) and time.time() - last_clear_time > 1:
                clear(canvas)
                last_clear_time = time.time()
                prev = None

            # ---- Eraser (4 fingers) ----
            elif iu and mu and ru and pu:
                erase(canvas, x, y, ERASER_RADIUS)
                prev = None

            # ---- Reset stroke ----
            elif thumb_index_touch(lm, w, h):
                prev = None

            # ---- Draw ----
            elif iu and not mu:
                if prev:
                    brush = brush_types[brush_index]

                    if brush == "NORMAL":
                        draw_normal(canvas, prev, (x, y), current_color, brush_thickness)
                    elif brush == "NEON":
                        draw_neon(canvas, prev, (x, y), current_color, brush_thickness)
                    elif brush == "DOTTED":
                        draw_dotted(canvas, prev, (x, y), current_color, brush_thickness)
                    elif brush == "PIXEL":
                        draw_pixel(canvas, prev, (x, y), current_color, brush_thickness)

                prev = (x, y)
            else:
                prev = None

        frame = cv2.addWeighted(frame, 1, canvas, 1, 0)

    # ================= GALLERY =================
    elif state == "GALLERY":
        frame[:] = current_theme["bg"]
        files = list_drawings()
        draw_gallery(frame, files, selected_index)

        if lm and files:
            y = int(lm[8].y * h)
            selected_index = max(
                0, min(len(files) - 1, (y - 120) // 60)
            )
            if thumb_index_touch(lm, w, h):
                img = cv2.imread(os.path.join("drawings", files[selected_index]))
                if img is not None:
                    canvas[:] = cv2.resize(img, (CANVAS_W, CANVAS_H))
                    state = "DRAW"

    # ---------------- DISPLAY ----------------
    cv2.imshow("Air Canvas", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
