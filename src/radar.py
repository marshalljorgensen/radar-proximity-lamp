import math
import time

CX, CY = 64, 63
R = 47
R_MID = R // 2
MAX_DIST = 3.75
BIN = 3
TOP_Y = 4

FILLED = [
    (5, (0b01110, 0b11111, 0b11111, 0b01110)),
    (3, (0b010, 0b111, 0b010)),
    (1, (0b1,)),
]

HOLLOW = [
    (5, (0b01110, 0b10001, 0b10001, 0b10001, 0b01110)),
    (3, (0b111, 0b101, 0b111)),
    (1, (0b1,)),
]

dots = {}


def to_xy(angle, length):
    a = math.radians(angle)
    x = int(round(CX + length * math.cos(a)))
    y = int(round(CY - length * math.sin(a)))
    return x, y


def dist_to_radius(dist):
    return min(dist, MAX_DIST) / MAX_DIST * R


def bin_key(angle):
    return int(angle // BIN) * BIN


def bin_center(key):
    return key + BIN / 2


def age_ms(t):
    return time.ticks_diff(time.ticks_ms(), t)


def stage_for(t, hold_ms):
    if hold_ms <= 0:
        return None
    frac = age_ms(t) / hold_ms
    if frac >= 1:
        return None
    return int(frac * len(FILLED))


def is_newer(t_a, t_b):
    return time.ticks_diff(t_a, t_b) > 0


def add_dot(angle, dist):
    dots[bin_key(angle)] = (dist, time.ticks_ms())
    
    pass


def remove_expired(hold_ms):
    expired = []
    for key, (dist, t) in dots.items():
        if stage_for(t, hold_ms) is None: expired.append(key)
    for key in expired:
        del dots[key]
    pass


def find_newest():
    newest = None
    for key, (dist, t) in dots.items():
        if newest is None or is_newer(t, dots[newest][1]):
            newest = key
    return newest


def draw_shape(oled, shape, x, y):
    width, rows = shape
    left = x - width // 2
    top = y - len(rows) // 2
    for dy, bits in enumerate(rows):
        for dx in range(width):
            if bits & (1 << (width - 1 - dx)):
                oled.pixel(left + dx, top + dy, 1)
    pass


def draw_top(oled, newest_key):
    if newest_key is None:
        return
    else: 
        dist = dots[newest_key][0]
        oled.text("Last Hit: {:.2f}m".format(dist), 4, TOP_Y)
    pass


def draw_radar(oled, angle, hold_ms, right, left):
    oled.fill(0)
    remove_expired(hold_ms)
    oled.ellipse(CX, CY, R, R, 1, False, 0b0011)
    oled.ellipse(CX, CY, R_MID, R_MID, 1, False, 0b0011)
    for edge in (right, left):
        x1, y1 = to_xy(edge, R - 6)
        x2, y2 = to_xy(edge, R)
        oled.line(x1, y1, x2, y2, 1)
    if left - right >= 15:
        x1, y1 = to_xy(angle, 20)
        x2, y2 = to_xy(angle, R)
        oled.line(x1, y1, x2, y2, 1)
    newest = find_newest()
    for key, (dist, t) in dots.items():
        stage = stage_for(t, hold_ms)
        if stage is None:
            continue
        x, y = to_xy(bin_center(key), dist_to_radius(dist))
        if key == newest: shape = HOLLOW[stage]
        else: shape = FILLED[stage]
        draw_shape(oled, shape, x, y)
    draw_top(oled, newest)
    oled.show()

