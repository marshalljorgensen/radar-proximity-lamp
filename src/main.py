from machine import I2C, Pin, ADC, PWM
from ssd1306 import SSD1306_I2C
from vl53l1x import VL53L1X
import time
from radar import add_dot, draw_radar


NEAR_DIST = 0.25
FAR_DIST = 3.75
MIN_LEVEL = 0.2
FADE = 0.1

xshut = Pin(6, Pin.OUT, value=1)
time.sleep_ms(10)
i2c_prox = I2C(1, sda=Pin(18), scl=Pin(19), freq=100000)
prox_sensor = VL53L1X(i2c_prox)

i2c_oled = I2C(0, sda=Pin(20), scl=Pin(21), freq=400000)
oled = SSD1306_I2C(128, 64, i2c_oled)
dist = ADC(Pin(26))
delay = ADC(Pin(27))
sweep = ADC(Pin(28))

Off_state = Pin(10, Pin.IN, Pin.PULL_UP)
On_state = Pin(11, Pin.IN, Pin.PULL_UP)
laser = Pin(7, Pin.OUT, value = 0)
servo = PWM(Pin(2))
servo.freq(50)
controller = PWM(Pin(4))
controller.freq(20000)
controller.duty_u16(0)
servo_angle = 90
servo_dir = 1
dist_val = 0.25
delay_val = 0
sweep_val = 0
detect = None
last_dist = 0
curr_brightness = 0
saved_dials = None
last_change = None
MENU_TIME = 3000
DEAD_ZONE = .03
state = None
changed = None


def user_readings():
    rawdist = dist.read_u16()
    rawdelay = delay.read_u16()
    rawsweep = sweep.read_u16()
    d = rawdist / 65535
    dl = rawdelay / 65535
    s = rawsweep / 65535
    return d, dl, s


def show_readings(d, dl, s):
    global delay_val, dist_val, sweep_val
    dist = .25 + d * (3.75 - .25)
    delay = int(dl * 120)
    sweep = int(s * 180)

    right = 90 - sweep / 2
    left = 90 + sweep / 2
    delay_val = delay
    dist_val = dist
    sweep_val = sweep
    return left, right

def show_settings():
    global delay_val, dist_val, sweep_val

    oled.fill(0)
    oled.text("ECEN307", 0, 0)
    oled.text("DIST:{:.2f}m".format(dist_val), 0, 16)
    oled.text("DELAY:" + str(delay_val) + "s", 0, 24)
    oled.text("SWEEP:" + str(sweep_val) + "deg", 0, 32)
    oled.text("LIGHT:" + str(int(curr_brightness * 100)) + "%", 0, 40)
    oled.show()

def dials_changed(d, dl, s):
    global saved_dials, last_change
    now = time.ticks_ms()
    if saved_dials is None:
        saved_dials = [d, dl, s]
        last_change = now
        return
    for i, val in enumerate((d, dl, s)):
        if abs(val - saved_dials[i]) > DEAD_ZONE:
            saved_dials[i] = val
            last_change = now

def Menu():
    if last_change is None:
        return False
    elif (time.ticks_diff(time.ticks_ms(), last_change) < MENU_TIME): return True
    else: return False


def servo_sweep(left, right):
    global servo_angle, servo_dir
    servo_angle = servo_angle + 2 * servo_dir
    if servo_angle > left:
        servo_angle = left
        servo_dir = -1
    if servo_angle < right:
        servo_angle = right
        servo_dir = 1

    pulse = int(500000 + (servo_angle / 180) * (2500000 - 500000))
    servo.duty_ns(pulse)


def delay_time(curr_dist):
    global detect, last_dist, curr_brightness

    if curr_dist is not None and curr_dist < dist_val:
        detect = time.ticks_ms()
        last_dist = curr_dist
        add_dot(servo_angle, curr_dist)

    target = 0
    if detect is not None:
        elapsed = time.ticks_diff(time.ticks_ms(), detect) / 1000
        if elapsed < delay_val:
            closeness = (FAR_DIST - last_dist) / (FAR_DIST - NEAR_DIST)
            closeness = max(0, min(1, closeness))
            target = MIN_LEVEL + closeness * (1 - MIN_LEVEL)

    curr_brightness = curr_brightness + (target - curr_brightness) * FADE

    controller.duty_u16(int(curr_brightness * curr_brightness * 65535))


def read_prox():
    try:
        mm = prox_sensor.read()
    except OSError:
        return None
    if mm is None:
        return None
    return mm / 1000

def check_state():
    global state
    global changed
    if Off_state.value() == 0: #off state
        if state == 0:
            state = 0 
        else:
            state = 0
            changed = 1
    elif On_state.value() == 0: #on state
        if state == 1:
            state = 1 
        else:
            state = 1
            changed = 1
    else: #auto state
        if state == 2:
            state = 2
        else:
            state = 2
            changed = 1
    

while True: 
    check_state()
    if changed:
        changed = 0
        now = time.ticks_ms()
        laser.off()
    if state == 0:
        oled.fill(0)
        oled.show()
        controller.duty_u16(0)
        curr_brightness = 0
        detect = None
        laser.off()
    elif state == 1:
        controller.duty_u16(65535)
        curr_brightness = 1
        elapsed = time.ticks_diff(time.ticks_ms(), now) / 1000
        if elapsed > 3:
            oled.fill(0)
            oled.show()
        elif elapsed <= 3:
            oled.fill(0)
            oled.text("Mode: On", 0, 0)
            oled.show()
    elif state == 2:
        d, dl, s = user_readings()
        dials_changed(d, dl, s)
        left, right = show_readings(d, dl, s)
        servo_sweep(left, right)
        curr_dist = read_prox()
        delay_time(curr_dist)
        if Menu(): 
            laser.on()
            show_settings()
        else: 
            draw_radar(oled, servo_angle, delay_val * 1000, right, left)
            if delay_val <= 5:
                laser.on()
            else: laser.off()




