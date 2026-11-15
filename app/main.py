from fastapi import FastAPI

from app.api.middleware import add_middleware
from app.api.routes.golden_records import router as golden_records_router
from app.api.routes.health import router as health_router
from app.api.routes.matching import router as matching_router
from app.api.routes.records import router as records_router
from app.core.config import get_settings
from app.database.connection import init_db

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")
add_middleware(app)

app.include_router(health_router, prefix=settings.api_prefix)
app.include_router(records_router, prefix=settings.api_prefix)
app.include_router(matching_router, prefix=settings.api_prefix)
app.include_router(golden_records_router, prefix=settings.api_prefix)

init_db()


@app.get("/")
def root() -> dict[str, str]:
    return {"message": settings.app_name}
