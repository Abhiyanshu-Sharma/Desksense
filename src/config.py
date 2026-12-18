import json
from pathlib import Path

CONFIG_PATH = Path(__file__).parent.parent / "config.json"


def load_or_ask_config() -> dict:
    """Load saved permissions, or ask the user on first run."""
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    print("\n--- DeskSense First-Time Setup ---")
    allow_camera = input("Allow camera access for presence tracking? (y/n): ").strip().lower() == "y"
    run_on_startup = input("Start DeskSense automatically with Windows? (y/n): ").strip().lower() == "y"

    config = {
        "allow_camera": allow_camera,
        "run_on_startup": run_on_startup,
    }
    CONFIG_PATH.write_text(json.dumps(config, indent=2), encoding="utf-8")
    return config