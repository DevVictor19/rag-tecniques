from langfuse import Langfuse
from langfuse.langchain import CallbackHandler
from app.core.settings import settings

langfuse = Langfuse(
    public_key=settings.langfuse_public_key,
    secret_key=settings.langfuse_secret_key,
    base_url=settings.langfuse_base_url,
)

langfuse_handler = CallbackHandler()
