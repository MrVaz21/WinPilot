import pyautogui
from context import Context
def normalize_coords(x: int, y: int):
    width, height = pyautogui.size()

    coord_x = round(x / 1000 * (width - 1))
    coord_y = round(y / 1000 * (height - 1))

    coord_x = max(2, min(coord_x, width - 3))
    coord_y = max(2, min(coord_y, height - 3))

    return coord_x, coord_y
def click(coord_x, coord_y, is_double: bool = False):
    coord_x, coord_y = normalize_coords(coord_x, coord_y)
    if not is_double:
        pyautogui.click(coord_x, coord_y)
    else:
        pyautogui.doubleClick(coord_x, coord_y)
    width, height = pyautogui.size()

    text = f"Размер экрана: {width}x{height} пикселей."
    return text



def click_to_ui_element(context: Context, ui_id ,is_double: bool = False):
    for element in context.get_ui_elements():
        if element.id == ui_id:
            coord_x, coord_y =element.x, element.y
            if is_double:
                pyautogui.doubleClick(coord_x, coord_y)
            else:
                pyautogui.click(coord_x, coord_y)



def press(key):
    pyautogui.press(key)
def write(text):
    pyautogui.write(text, interval=0.1)

def hotkey(keys):
    keys = [
        "winleft" if key == "win" else key
        for key in keys
    ]

    print(f"Выполняю: {keys}")
    pyautogui.hotkey(*keys, interval=0.2)