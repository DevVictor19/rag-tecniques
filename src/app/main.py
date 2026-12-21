from fastapi import FastAPI

from app.core.settings import settings
from app.routes import health, query, upload

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

v1 = "/api/v1"

app.include_router(health.router, prefix=v1)
app.include_router(upload.router, prefix=v1)
app.include_router(query.router, prefix=v1)
