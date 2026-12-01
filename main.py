# main.py - Automated Pet Feeder (runs on the virtual ESP32 in Wokwi)
#
# Part 1: OUTPUT parts (Charvi): LED, buzzer, servo (the food gate)
# Part 2: INPUT part  (Aleesa): the button
# When the button is pressed, feed() runs.

from machine import Pin, PWM
from time import sleep_ms, ticks_ms, ticks_diff

# ---------- OUTPUT (Charvi) ----------
led = Pin(18, Pin.OUT)
buzzer = PWM(Pin(23), freq=880, duty_u16=0)
servo = PWM(Pin(13), freq=50)      # servo needs a 50 Hz signal


def set_servo(angle):
    """Move the servo. 0 = gate closed, 90 = gate open."""
    # 50 Hz means 20 ms per cycle. A 0.5 ms pulse = 0 degrees,
    # a 2.5 ms pulse = 180 degrees. duty_u16 goes from 0 to 65535.
    duty = 1638 + int(angle / 180 * 6554)
    servo.duty_u16(duty)


def beep(ms):
    buzzer.freq(880)
    buzzer.duty_u16(16000)         # sound on
    sleep_ms(ms)
    buzzer.duty_u16(0)             # sound off


def feed():
    """One feeding: beep, open the gate, wait, close the gate, tell the laptop."""
    led.on()
    beep(1000)                     # 1. warning beep
    set_servo(90)                  # 2. open the food gate
    sleep_ms(2000)                 # 3. let the food fall
    set_servo(0)                   # 4. close the gate
    led.off()
    print("FEED")                  # 5. LAST: the laptop starts the camera


# ---------- INPUT (Aleesa) ----------
button = Pin(4, Pin.IN, Pin.PULL_UP)

last_reading = button.value()
stable_state = last_reading
last_change = ticks_ms()

# ---------- START ----------
set_servo(0)                       # gate starts closed
print("Pet Feeder Ready!")

while True:
    now = ticks_ms()
    reading = button.value()

    # Debounce: only accept a change after it stays the same for 30 ms
    if reading != last_reading:
        last_change = now
        last_reading = reading

    if ticks_diff(now, last_change) >= 30:
        if reading != stable_state:
            stable_state = reading

            if stable_state == 0:          # button pressed
                feed()
                # feed() takes a few seconds, so re-read the button
                last_reading = button.value()
                stable_state = last_reading
                last_change = ticks_ms()

    sleep_ms(5)
