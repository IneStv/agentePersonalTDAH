from abc import ABC, abstractmethod
from typing import Any, List

import requests


class Airunner(ABC):
    initial_prompt: str = ""
    model: Any | None = None
    url: str | None = None
    api_key: str | None = None

    def __init__(
        self,
        model_name: str | None = None,
        url: str | None = None,
        api_key: str | None = None,
    ):
        self.model_name = model_name
        if url is not None:
            self.set_url(url)
        if api_key is not None:
            self.set_api_key(api_key)

    @abstractmethod
    def set_url(self, url: str):
        pass

    @abstractmethod
    def set_api_key(self, api_key: str) -> Any:
        pass

    @abstractmethod
    def load_model(self, model_name: str) -> bool:
        pass

    @abstractmethod
    def unload_model(self, model_name: str) -> bool:
        pass

    @abstractmethod
    def respond(self, prompt: str) -> Any:
        pass

    def setInitialPrompt(self, initial_prompt: str):
        self.initial_prompt = initial_prompt

    @abstractmethod
    def addMCPServer(self, *args, **kwargs):
        pass

    def setMaxTokens(self, max_tokens: int):
        self.max_tokens = max_tokens


class AirunnerLmStudio(Airunner):
    def __init__(
        self,
        model_name: str | None = None,
        url: str | None = "http://localhost:1234/api/v1/",
        api_key: str | None = None,
    ):
        super().__init__(model_name, url, api_key)
        self.mcp_servers: List[str] = []

    def unload_model(self, model_name: str) -> bool:
        payload = {"instance_id": model_name}
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}" if self.api_key else "",
        }
        if self.url is None:
            raise ValueError("URL no configurada.")
        response = requests.post(
            self.url + "models/unload", json=payload, headers=headers
        )
        if response.status_code != 200:
            return False
        if self.model_name == model_name:
            self.model_name = None
        return True

    def load_model(self, model_name: str) -> bool:
        if self.model_name == model_name:
            return True  # El modelo ya está cargado
        if self.model_name is not None:
            unloaded = self.unload_model(self.model_name)
            if not unloaded:
                return False

        payload = {
            "model": model_name,
            "context_length": self.max_tokens,
            "flash_attention": True,
            "echo_load_config": True,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}" if self.api_key else "",
        }
        if self.url is None:
            raise ValueError("URL no configurada.")

        response = requests.post(
            self.url + "models/load", json=payload, headers=headers
        )
        if response.status_code != 200:
            return False
        self.model_name = model_name
        return True

    def set_url(self, url: str):
        # url base del endpoint chat
        self.url = url

    def set_api_key(self, api_key: str):
        self.api_key = api_key

    def addMCPServer(
        self,
        server_label: str,
    ):
        self.mcp_servers.append(server_label)

    def respond(self, prompt: str) -> str:
        if self.model_name is None:
            raise ValueError("Model name no configurado.")
        if self.url is None:
            raise ValueError("URL no configurada.")

        payload = {
            "model": self.model_name,
            "input": prompt,
            "context_length": self.max_tokens,
            "system_prompt": self.initial_prompt,
        }

        # Añadir MCP si existen
        if self.mcp_servers:
            payload["integrations"] = self.mcp_servers

        headers = {
            "Content-Type": "application/json",
        }

        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        response = requests.post(self.url + "chat", json=payload, headers=headers)

        if response.status_code != 200:
            raise RuntimeError(f"Error LM Studio API: {response.text}")

        return response.json()


def AirunnerFactory(
    api_type: str,
    model_name: str | None = None,
    url: str | None = None,
    api_key: str | None = None,
) -> Airunner:
    if api_type == "lmstudio":
        return AirunnerLmStudio(model_name, url, api_key)
    else:
        raise ValueError(f"Tipo de API no soportado: {api_type}")
