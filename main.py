import time
from src.config import load_or_ask_config
from src.context_card import get_active_window_title
from src.presence import run_presence
from src.startup import sync_startup

last_window = get_active_window_title()


def update_window():
    global last_window
    current = get_active_window_title()
    if current:
        last_window = current


def handle_state(state, away_seconds):
    global last_window

    if state == "AT_DESK" and away_seconds is not None:
        print(f"Welcome back! Away for {away_seconds}s | Last active: {last_window}")
    elif state == "AWAY":
        last_window = get_active_window_title()
        print("State: AWAY")
    elif state == "WAKE_FROM_SLEEP":
        print(f"Woke up from sleep ({away_seconds}s) | Last active: {last_window}")
    else:
        print(f"State: {state}")


def run_window_only():
    global last_window
    print("Camera disabled — running window tracking only.")
    try:
        while True:
            current = get_active_window_title()
            if current != last_window:
                print(f"Active window: {current}")
                last_window = current
            time.sleep(1.0)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    config = load_or_ask_config()
    sync_startup(config["run_on_startup"])
    if config["allow_camera"]:
        run_presence(handle_state, on_tick=update_window)
    else:
        run_window_only()