from openai import OpenAI
from context import Context
from gigachat import GigaChat
from context import UIElement
import json
class ProviderNotSelected(Exception):
    pass
class NoCredentials(Exception):
    pass
class NoScope(Exception):
    pass

class ModelNotSelected(Exception):
    pass

class ProviderNotSupported(Exception):
    pass

class NoApiKey(Exception):
    pass

class NoBaseUrl(Exception):
    pass

class NoCert(Exception):
    pass
class LLMProvider:
    def __init__(self, provider: str | None = None, **kwargs):
        self.vision_mode = kwargs["vision_mode"]

        if provider is None:
            raise ProviderNotSelected
        self.provider = provider
        if provider == "gigachat":
            if kwargs.get("credentials") is None:
                raise NoCredentials
            self.credentials = kwargs["credentials"]
            if kwargs.get("scope") is None:
                raise NoScope
            self.scope = kwargs["scope"]

            if kwargs.get("model") is None:
                raise ModelNotSelected
            self.model = kwargs["model"]

            if kwargs.get("cert_path") is None:
                raise NoCert("Please select cert to chat with gigachat")
            self.cert_path = kwargs["cert_path"]
            self.client = GigaChat(
                credentials=self.credentials,
                scope=self.scope,
                base_url="https://api.giga.chat/v1",
                verify_ssl_certs = True,
                ca_bundle_file = self.cert_path
            )
        elif provider == "openai":
            if kwargs.get("api_key") is None:
                raise NoApiKey
            self.api_key = kwargs["api_key"]
            if kwargs.get("base_url") is None:
                raise NoBaseUrl
            self.base_url = kwargs["base_url"]
            if kwargs.get("model") is None:
                raise ModelNotSelected
            self.model = kwargs["model"]

            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        else:
            raise ProviderNotSupported
    def chat(self, context: Context):
        if self.provider == "gigachat":

            messages = [message.copy() for message in context.get_()]
            path = context.get_image()
            file_id = None

            try:
                if path is not None:
                    with open(path, "rb") as file:
                        uploaded_file = self.client.upload_file(
                            file,
                            purpose="general"
                        )

                    file_id = uploaded_file.id_
                    instruction = "Проанализируй актуальный скриншот"

                    if messages and messages[-1]["role"] == "user":
                        messages[-1]["content"] += "\n" + instruction
                        messages[-1]["attachments"] = [file_id]
                    else:
                        messages.append({
                            "role": "user",
                            "content": instruction,
                            "attachments": [file_id]
                        })

                print("Модель:", self.model)
                print("Последнее сообщение:", messages[-1])

                response = self.client.chat({
                    "model": self.model,
                    "messages": messages
                })

                return response.choices[0].message.content

            finally:
                if file_id is not None:
                    try:
                        self.client.delete_file(file_id)
                    except Exception as e:
                        print(f"Ошибка удаления файла: {e}")
        elif self.provider == "openai":
            messages = context.get_()

            if self.vision_mode == "screenshot":
                code = context.get_image()
                if code is not None:
                    messages = messages + [{"role": "user", "content": [{"type": "text", "text": "Актуальный скриншот"},{"type": "image_url", "image_url": {"url": code}}]}]
            elif self.vision_mode == "ui":

                elements = context.get_ui_elements()

                llm_data = json.dumps(
                    [element.to_llm() for element in elements],
                    ensure_ascii=False
                )


                messages = messages + [{
                    "role": "user",
                    "content": f"Актуальные элементы интерфейса:\n{llm_data}"
                }]

            response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    response_format={"type": "json_object"}
                )

            return response.choices[0].message.content