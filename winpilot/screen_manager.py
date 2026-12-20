from PIL import ImageGrab, ImageDraw
from io import BytesIO
from pathlib import Path
import base64
from pywinauto import Desktop
import win32gui

from context import UIElement
def get_screenshot(provider) -> str:
    mode = "base64"
    if provider =="gigachat":
        mode = "image"
    screenshot = ImageGrab.grab()
    draw = ImageDraw.Draw(screenshot)

    width, height = screenshot.size
    step = 100

    for x in range(0, width, step):
        draw.line((x, 0, x, height), fill="red", width=1)

    for y in range(0, height, step):
        draw.line((0, y, width, y), fill="red", width=1)

    for x in range(0, width, step):
        for y in range(0, height, step):
            draw.text(
                (x + 3, y + 3),
                f"{x},{y}",
                fill="red",
                stroke_width=1,
                stroke_fill="white"
            )

    if mode == "base64":
        with BytesIO() as buffer:
            screenshot.save(buffer, format="PNG")

            encoded = base64.b64encode(
                buffer.getvalue()
            ).decode("utf-8")

        return f"data:image/png;base64,{encoded}"

    else:
        path = Path.cwd() / "screenshot.png"
        screenshot.save(path, format="PNG")

        return str(path)


def get_ui_info() -> list[UIElement]:
    hwnd = win32gui.GetForegroundWindow()

    if not hwnd:
        return []

    desktop = Desktop(backend="uia")
    window = desktop.window(handle=hwnd)

    elements = []

    for element in window.descendants():

        if not element.is_visible():
            continue

        if not element.is_enabled():
            continue

        info = element.element_info
        rect = element.rectangle()

        if rect.width() <= 0 or rect.height() <= 0:
            continue

        elements.append(
            UIElement(
                id=len(elements),
                name=info.name,
                type=info.control_type,
                x=(rect.left + rect.right) // 2,
                y=(rect.top + rect.bottom) // 2
            )
        )

    return elements