from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.settings import settings


class ChatService:
    __model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=settings.google_api_key,
        max_tokens=None,
        timeout=None,
        max_retries=2,
        temperature=0.4,
    )
    __messages = [("system", "You are a helpful assistant.")]

    def query_llm(self, prompt: str) -> tuple[str, list]:
        self.__messages.append(("user", prompt))
        ai_msg = self.__model.invoke(self.__messages)
        return ai_msg.text, []  ## When rag retrieval is implemented


chat = ChatService()
