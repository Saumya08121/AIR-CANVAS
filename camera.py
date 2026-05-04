import cv2

def init_camera():
    return cv2.VideoCapture(0, cv2.CAP_DSHOW)

def get_frame(cap):
    ok, frame = cap.read()
    if not ok:
        return None
    return cv2.flip(frame, 1)
