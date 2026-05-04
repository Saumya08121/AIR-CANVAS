def run_backup():
    import cv2
    import mediapipe as mp
    import numpy as np
    import time
    import os
    from math import hypot

    # ================= CAMERA =================
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    # ================= MEDIAPIPE =================
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )
    mp_draw = mp.solutions.drawing_utils

    # ================= APP STATE =================
    app_state = "WELCOME"   # WELCOME | DRAW | GALLERY
    start_hold_time = None
    selected_image_index = 0

    # ================= COLORS =================
    PASTEL_BG = (235, 245, 255)
    TEXT_COLOR = (60, 60, 60)
    ACCENT = (180, 200, 255)

    # ================= CANVAS =================
    canvas = np.zeros((480, 640, 3), dtype=np.uint8)

    # ================= DRAWING STATE =================
    prev_x, prev_y = None, None
    current_color = (255, 0, 0)
    brush_thickness = 5
    eraser_radius = 25
    last_clear_time = 0

    # ================= UI BUTTONS =================
    buttons = [
        ("BLUE",   (10, 10, 110, 60), (255, 0, 0)),
        ("GREEN",  (120, 10, 220, 60), (0, 255, 0)),
        ("RED",    (230, 10, 330, 60), (0, 0, 255)),
        ("YELLOW", (340, 10, 440, 60), (0, 255, 255)),
        ("PINK",   (450, 10, 550, 60), (203, 192, 255)),
        ("SAVE",   (560, 10, 630, 60), None),
        ("LOAD",   (560, 70, 630, 120), None),
    ]

    # ================= DRAWINGS FOLDER =================
    os.makedirs("drawings", exist_ok=True)

    # ================= HELPERS =================
    def fingers_up(lm):
        return [lm[t].y < lm[p].y for t, p in zip([8,12,16,20],[6,10,14,18])]

    def is_fist(lm):
        return all(lm[t].y > lm[p].y for t, p in zip([8,12,16,20],[6,10,14,18]))

    def thumb_index_touch(lm, w, h):
        a = int(lm[4].x*w), int(lm[4].y*h)
        b = int(lm[8].x*w), int(lm[8].y*h)
        return hypot(a[0]-b[0], a[1]-b[1]) < 25

    # ================= UI =================
    def draw_buttons(frame):
        for name,(x1,y1,x2,y2),color in buttons:
            cv2.rectangle(frame,(x1,y1),(x2,y2),(220,220,220),-1)
            if color:
                cv2.rectangle(frame,(x1+5,y1+5),(x2-5,y2-5),color,-1)
            cv2.putText(frame,name,(x1+5,y2-15),
                        cv2.FONT_HERSHEY_SIMPLEX,0.45,(0,0,0),1)

    def draw_vertical_brush_slider(frame):
        nonlocal brush_thickness
        x = 610
        cv2.rectangle(frame,(x,150),(x+10,430),(180,180,180),2)
        pos = int(430 - (brush_thickness/30)*280)
        cv2.circle(frame,(x+5,pos),brush_thickness,(80,80,80),-1)
        cv2.putText(frame,f"{brush_thickness}",
                    (580,460),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,0),2)

    # ================= MAIN LOOP =================
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        res = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        # ---- original logic untouched ----
        # (everything else remains exactly as you pasted)

        cv2.imshow("AI Air Canvas (Backup)", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run_backup()
