import cv2
import numpy as np

def draw_line(canvas, p1, p2, color, thick):
    cv2.line(canvas, p1, p2, color, thick, cv2.LINE_AA)

def erase(canvas, x, y, r):
    cv2.circle(canvas, (x, y), r, (0,0,0), -1)

def clear(canvas):
    canvas[:] = 0


# ---------- BRUSH TYPES ----------
def draw_normal(canvas, p1, p2, color, thickness):
    cv2.line(canvas, p1, p2, color, thickness, cv2.LINE_AA)


def draw_neon(canvas, p1, p2, color, thickness):
    # glow layers
    for t in range(thickness + 8, thickness, -2):
        cv2.line(canvas, p1, p2, color, t, cv2.LINE_AA)
    cv2.line(canvas, p1, p2, (255,255,255), thickness//2, cv2.LINE_AA)


def draw_dotted(canvas, p1, p2, color, thickness):
    dist = int(np.hypot(p2[0]-p1[0], p2[1]-p1[1]))
    if dist == 0:
        return
    for i in range(0, dist, thickness * 2):
        x = int(p1[0] + (p2[0]-p1[0]) * i / dist)
        y = int(p1[1] + (p2[1]-p1[1]) * i / dist)
        cv2.circle(canvas, (x, y), thickness//2, color, -1)


def draw_pixel(canvas, p1, p2, color, size):
    step = size * 2
    for x in range(p1[0], p2[0], step):
        for y in range(p1[1], p2[1], step):
            cv2.rectangle(
                canvas,
                (x, y),
                (x+size, y+size),
                color,
                -1
            )

def draw_brush_stroke(canvas, p1, p2, color, brush_type, thickness):
    if brush_type == "NORMAL":
        draw_normal(canvas, p1, p2, color, thickness)
    elif brush_type == "NEON":
        draw_neon(canvas, p1, p2, color, thickness)
    elif brush_type == "DOTTED":
        draw_dotted(canvas, p1, p2, color, thickness)
    elif brush_type == "PIXEL":
        draw_pixel(canvas, p1, p2, color, thickness)
    