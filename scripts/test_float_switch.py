"""Hardware test: float switch on GPIO22 (pin 15) to GND (pin 9)."""

from signal import pause

from gpiozero import Button

FLOAT_PIN = 22

float_switch = Button(FLOAT_PIN, pull_up=True)
float_switch.when_pressed = lambda: print("Switch CLOSED")
float_switch.when_released = lambda: print("Switch OPEN")

print(f"Watching float switch on GPIO{FLOAT_PIN}. Move the float. Ctrl+C to stop.")
pause()
