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
    global brush_thickness
    x = 610
    cv2.rectangle(frame,(x,150),(x+10,430),(180,180,180),2)
    pos = int(430 - (brush_thickness/30)*280)
    cv2.circle(frame,(x+5,pos),brush_thickness,(80,80,80),-1)
    cv2.putText(frame,f"{brush_thickness}",
                (580,460),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,0),2)

def check_button_click(x, y):
    global current_color, canvas, app_state

    for name,(x1,y1,x2,y2),color in buttons:
        if x1 < x < x2 and y1 < y < y2:
            if name == "SAVE":
                filename = f"drawings/canvas_{int(time.time())}.png"
                cv2.imwrite(filename, canvas)
                print("Saved:", filename)

            elif name == "LOAD":
                app_state = "GALLERY"

            else:
                current_color = color

# ================= PIXEL ART =================
def pixel(f,x,y,s,c): 
    cv2.rectangle(f,(x,y),(x+s,y+s),c,-1)

def draw_pixel_camera(f,cx,cy):
    cv2.rectangle(f,(cx-40,cy-20),(cx+40,cy+20),ACCENT,-1)
    cv2.circle(f,(cx,cy),14,(255,255,255),-1)
    cv2.circle(f,(cx,cy),7,ACCENT,-1)
    cv2.rectangle(f,(cx-20,cy-35),(cx+20,cy-20),ACCENT,-1)

def draw_cloud(f,x,y,s):
    for i in range(7):
        for j in range(3):
            pixel(f,x+i*s,y+j*s,s,(210,225,255))
    cv2.putText(f,"HELLO!",(x+10,y+35),
                cv2.FONT_HERSHEY_SIMPLEX,0.6,(80,110,200),2)

def draw_smiley(f,x,y,s):
    for i in range(6):
        for j in range(6):
            pixel(f,x+i*s,y+j*s,s,(0,255,255))
    pixel(f,x+s,y+2*s,s,(0,0,0))
    pixel(f,x+4*s,y+2*s,s,(0,0,0))
    pixel(f,x+2*s,y+4*s,s,(0,0,0))
    pixel(f,x+3*s,y+4*s,s,(0,0,0))

def draw_bunny(f,x,y,s):
    for i in range(1,6):
        for j in range(2,6):
            pixel(f,x+i*s,y+j*s,s,(255,255,255))
    pixel(f,x+2*s,y+3*s,s,(0,0,0))
    pixel(f,x+4*s,y+3*s,s,(0,0,0))

def draw_flower(f,x,y,s):
    for dx,dy in [(2,0),(1,1),(3,1),(0,2),(4,2),(1,3),(3,3),(2,4)]:
        pixel(f,x+dx*s,y+dy*s,s,(200,150,255))
    pixel(f,x+2*s,y+2*s,s,(0,255,255))
    for i in range(5,10):
        pixel(f,x+2*s,y+i*s,s,(120,200,120))
    pixel(f,x+1*s,y+7*s,s,(120,200,120))

# ================= GALLERY =================
def draw_gallery(frame):
    global selected_image_index
    frame[:] = PASTEL_BG
    files = [f for f in os.listdir("drawings") if f.endswith(".png")]

    cv2.putText(frame,"Select a drawing",
                (180,40),cv2.FONT_HERSHEY_SIMPLEX,1,TEXT_COLOR,3)

    for i,fname in enumerate(files[:5]):
        y = 120 + i*70
        color = (255,0,0) if i == selected_image_index else (0,0,0)
        cv2.putText(frame,fname,(80,y),
                    cv2.FONT_HERSHEY_SIMPLEX,0.6,color,2)

# ================= WELCOME =================
def draw_welcome_screen(frame):
    frame[:] = PASTEL_BG
    draw_cloud(frame,230,20,10)
    draw_smiley(frame,280,70,10)
    draw_pixel_camera(frame,320,180)
    draw_bunny(frame,40,260,12)
    draw_flower(frame,540,260,10)

    cv2.putText(frame,"Welcome to Air Canvas",
                (110,290),cv2.FONT_HERSHEY_SIMPLEX,1,TEXT_COLOR,3)
    cv2.putText(frame,"Raise INDEX finger to start",
                (120,350),cv2.FONT_HERSHEY_SIMPLEX,0.7,TEXT_COLOR,2)

# ================= MAIN LOOP =================
while True:
    ok, frame = cap.read()
    if not ok:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    res = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    # -------- WELCOME --------
    if app_state == "WELCOME":
        draw_welcome_screen(frame)
        if res.multi_hand_landmarks:
            lm = res.multi_hand_landmarks[0].landmark
            if lm[8].y < lm[6].y:
                start_hold_time = start_hold_time or time.time()
                if time.time() - start_hold_time > 1:
                    app_state = "DRAW"
            else:
                start_hold_time = None

    # -------- GALLERY --------
    elif app_state == "GALLERY":
        draw_gallery(frame)
        if res.multi_hand_landmarks:
            lm = res.multi_hand_landmarks[0].landmark
            y = int(lm[8].y * h)
            selected_image_index = max(0, min(4, (y - 120) // 70))

            if thumb_index_touch(lm, w, h):
                files = [f for f in os.listdir("drawings") if f.endswith(".png")]
                if files:
                    img = cv2.imread(os.path.join("drawings", files[selected_image_index]))
                    if img is not None:
                        canvas[:] = cv2.resize(img, (640, 480))
                        app_state = "DRAW"

    # -------- DRAW --------
    else:
        draw_buttons(frame)
        draw_vertical_brush_slider(frame)

        if res.multi_hand_landmarks:
            lm = res.multi_hand_landmarks[0].landmark
            mp_draw.draw_landmarks(frame, res.multi_hand_landmarks[0],
                                   mp_hands.HAND_CONNECTIONS)

            iu, mu, ru, pu = fingers_up(lm)
            x, y = int(lm[8].x * w), int(lm[8].y * h)

            # Brush slider
            if 150 < y < 430 and 600 < x < 620:
                brush_thickness = max(1, min(30, int((430 - y) / 10)))

            # Clear
            if is_fist(lm) and time.time() - last_clear_time > 1:
                canvas[:] = 0
                last_clear_time = time.time()

            # New stroke
            elif thumb_index_touch(lm, w, h):
                prev_x = prev_y = None

            # Erase
            elif iu and mu and ru and pu:
                cv2.circle(canvas, (x, y), eraser_radius, (0, 0, 0), -1)

            # Draw
            elif iu and not mu:
                if prev_x is None:
                    prev_x, prev_y = x, y
                cv2.line(canvas, (prev_x, prev_y), (x, y),
                         current_color, brush_thickness)
                prev_x, prev_y = x, y

                # Button clicks
                if y < 130:
                    check_button_click(x, y)

            else:
                prev_x = prev_y = None

        frame = cv2.addWeighted(frame, 1, canvas, 1, 0)

    cv2.imshow("AI Air Canvas", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
cv2.rectangle(frame,(500,80),(560,130),(220,220,220),-1)
cv2.putText(
        frame,
        "SAVE",
        (510,120),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0,0,0),
        2
    )
cv2.rectangle(frame,(570,80),(630,130),(220,220,220),-1)
cv2.putText(
        frame,
        "LOAD",
        (580,120),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0,0,0),
        2
    )