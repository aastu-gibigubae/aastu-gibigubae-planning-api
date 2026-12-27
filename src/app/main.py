from fastapi import FastAPI

from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug
)



@app.get("/api/v1/health")
def health_check():
    return {
        "status": "Healthy, API is running"
    }