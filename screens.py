import cv2
import time

# -------------------------------------------------
# Basic pixel helper
# -------------------------------------------------
def pixel(frame, x, y, s, color):
    cv2.rectangle(frame, (x, y), (x + s, y + s), color, -1)


# -------------------------------------------------
# Pixel elements (clean + centered)
# -------------------------------------------------
def draw_cloud(frame, cx, cy, s, color):
    t = time.time()
    float_y = int(4 * abs((t % 1) - 0.5))

    for i in range(-3, 4):
        for j in range(-1, 2):
            pixel(frame, cx + i * s, cy + j * s - float_y, s, color)


def draw_smiley(frame, cx, cy, s, color):
    for i in range(-2, 3):
        for j in range(-2, 3):
            pixel(frame, cx + i * s, cy + j * s, s, color)

    # eyes
    pixel(frame, cx - s, cy - s, s, (40, 40, 40))
    pixel(frame, cx + s, cy - s, s, (40, 40, 40))
    # smile
    pixel(frame, cx, cy + s, s, (40, 40, 40))


def draw_camera(frame, cx, cy, s, body_color, lens_color):
    for i in range(-3, 4):
        for j in range(-2, 3):
            pixel(frame, cx + i * s, cy + j * s, s, body_color)

    for i in range(-1, 2):
        for j in range(-1, 2):
            pixel(frame, cx + i * s, cy + j * s, s, lens_color)


def draw_flower(frame, cx, cy, s, petal_color, center_color, stem_color):
    for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
        pixel(frame, cx + dx * s, cy + dy * s, s, petal_color)

    pixel(frame, cx, cy, s, center_color)

    for i in range(1, 4):
        pixel(frame, cx, cy + i * s, s, stem_color)


# -------------------------------------------------
# FINAL WELCOME SCREEN (THEME AWARE)
# -------------------------------------------------
def welcome_screen(frame, theme):
    frame[:] = theme["bg"]

    h, w, _ = frame.shape
    cx = w // 2

    # Floating cloud
    draw_cloud(
        frame,
        cx,
        90,
        12,
        (230, 230, 230) if theme["name"] == "NIGHT" else (245, 240, 235),
    )

    cv2.putText(
        frame,
        "HELLO",
        (cx - 55, 120),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        theme["text"],
        2,
    )

    # Central icons (stacked, calm)
    draw_smiley(frame, cx, 170, 12, theme["accent"])
    draw_camera(
        frame,
        cx,
        235,
        10,
        theme["accent"],
        (255, 255, 255),
    )

    # Title
    cv2.putText(
        frame,
        "Air Canvas",
        (cx - 140, 320),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.4,
        theme["text"],
        3,
    )

    # Instruction
    cv2.putText(
        frame,
        "Raise index finger to start",
        (cx - 180, 360),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        theme["text"],
        2,
    )

    # Decorative flower (balanced)
    draw_flower(
        frame,
        cx + 210,
        340,
        10,
        theme["accent"],
        (255, 255, 200),
        (140, 200, 140),
    )

