from fastapi import FastAPI

from app.routes import health, upload, query
from app.core.settings import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

v1 = "/api/v1"

app.include_router(health.router, prefix=v1)
app.include_router(upload.router, prefix=v1)
app.include_router(query.router, prefix=v1)
