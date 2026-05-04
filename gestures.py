from math import hypot

def fingers_up(lm):
    return [lm[t].y < lm[p].y for t, p in zip([8,12,16,20],[6,10,14,18])]

def is_fist(lm):
    return all(lm[t].y > lm[p].y for t, p in zip([8,12,16,20],[6,10,14,18]))

def thumb_index_touch(lm, w, h, thresh=25):
    a = int(lm[4].x*w), int(lm[4].y*h)
    b = int(lm[8].x*w), int(lm[8].y*h)
    return hypot(a[0]-b[0], a[1]-b[1]) < thresh

