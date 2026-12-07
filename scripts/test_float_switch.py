"""Hardware test: float switch through the plantpi driver. Move the float. Ctrl+C to stop."""

import time
from pathlib import Path

from plantpi.config import load_config
from plantpi.hardware.float_switch import FloatSwitch, open_switch_input

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.toml"


def main() -> None:
    config = load_config(CONFIG_PATH)
    switch = open_switch_input(config.tank)
    tank = FloatSwitch(switch, config.tank)

    print(f"Watching the float switch on GPIO{config.tank.float_gpio}. Ctrl+C to stop.")
    last = None
    try:
        while True:
            now = tank.has_water()
            if now != last:
                print("Tank: water present" if now else "Tank: EMPTY")
                last = now
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        switch.close()


if __name__ == "__main__":
    main()
