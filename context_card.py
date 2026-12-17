import ctypes
import time

user32 = ctypes.windll.user32


def get_active_window_title() -> str:
    """Return the title of the currently focused Windows window."""
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return "Desktop"
    length = user32.GetWindowTextLengthW(hwnd)
    if length == 0:
        return "Desktop"
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value


if __name__ == "__main__":
    last_title = None
    try:
        while True:
            title = get_active_window_title()
            if title != last_title:
                print(f"Active window: {title}")
                last_title = title
            time.sleep(1.0)
    except KeyboardInterrupt:
        pass