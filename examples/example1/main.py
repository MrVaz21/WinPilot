from winpilot.agent import Agent
from config import GPT_API_KEY

qwen_model="qwen/qwen3.5-flash-02-23"
agent = Agent(model="gpt-4o", provider="openai", vision_mode="ui", api_key=GPT_API_KEY, base_url="https://api.proxyapi.ru/v1", context_mode="sliding_window", sliding_window_size = 12)
agent.do_task("Открой браузер, найди информацию о языке Python, его создателе, годе появления и основных областях применения. Собери информацию в текстовый файл и выведи результат сюда. Пиши только на английском", max_steps=50)