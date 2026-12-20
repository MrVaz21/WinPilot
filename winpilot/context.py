from collections import deque
from dataclasses import dataclass

@dataclass
class UIElement:
    id: int
    name: str
    type: str
    x: int
    y: int

    def to_llm(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type
        }
class Context:
    def __init__(self, mode: str = "default",  system_instruction: str | None = None, **kwargs):
        self.mode = mode
        if self.mode == "default":
            self.history = []
        if self.mode == "sliding_window":
            self.sliding_window_size = 10
            if kwargs.get("sliding_window_size") is not None:
                self.sliding_window_size = kwargs["sliding_window_size"]
            self.history = deque(maxlen=self.sliding_window_size)
        self.system_instruction = system_instruction
        if system_instruction is None:
            print("Предупреждение модель может работать странно без системной инструкции")
        self.main_task = None
        self.vision_mode =  kwargs["vision_mode"]

        if self.vision_mode == "screenshot":
            self.last_image = None
        elif self.vision_mode == "ui":
            self.ui_elements = None
    def add_image(self, item):
        self.last_image = item
    def add_ui_description(self, elements):
        self.ui_elements = elements
    def add_(self, item: dict):
        self.history.append(item)
    def set_main_task(self, main_task):
        self.main_task = main_task
    def get_(self):
        history = self.history
        if self.mode == "sliding_window":
            history = list(history)
        if self.main_task is not None:
            history = [{"role": "user", "content": self.main_task}] + history
        else:
            print("Предупреждение без главной задачи Агент может забыть его задачу")
        if self.system_instruction is not None:
            history = [{"role": "system", "content": self.system_instruction}]  + history

        return history
    def get_image(self):
        return self.last_image

    def get_ui_elements(self):
        return self.ui_elements
    def clear_(self):
        if self.mode == "sliding_window":
            self.history = deque(maxlen=self.sliding_window_size)
        elif self.mode == "default":
            self.history = []
        self.last_image = None
        self.ui_elements = None
        self.main_task = None