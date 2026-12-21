from langfuse.langchain import CallbackHandler

from app.core.settings import settings
from langfuse import Langfuse


class LangfuseClient:
    def __init__(self):
        self.__langfuse = Langfuse(
            public_key=settings.langfuse_public_key,
            secret_key=settings.langfuse_secret_key,
            base_url=settings.langfuse_base_url,
        )
        self.__langfuse_handler = CallbackHandler()

    def get_client(self) -> Langfuse:
        return self.__langfuse

    def get_handler(self) -> CallbackHandler:
        return self.__langfuse_handler


langfuse_client = LangfuseClient()
