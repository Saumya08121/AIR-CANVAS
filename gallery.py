import os
import cv2
from config import PASTEL_BG, TEXT_COLOR

def list_drawings():
    return [f for f in os.listdir("drawings") if f.endswith(".png")]

def draw_gallery(frame, files, selected):
    frame[:] = PASTEL_BG

    cv2.putText(frame, "Your Drawings",
                (200,50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, TEXT_COLOR, 3)

    for i,f in enumerate(files[:6]):
        y = 120 + i*60
        color = (255,0,0) if i == selected else (0,0,0)
        cv2.putText(frame, f,
                    (120,y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
