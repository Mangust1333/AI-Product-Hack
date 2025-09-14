import uvicorn
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from Schema.PresentationLayer.controllers.routers import api_router
from Schema.PresentationLayer.controllers.ui_routes import ui_router

def create_app() -> FastAPI:
    app = FastAPI(title="ETS API Gateway (Presentation Layer)")
    base_dir = Path(__file__).resolve().parent
    static_dir = base_dir / "ui" / "static"
    if not static_dir.exists():
        print(f"[WARN] Static directory not found: {static_dir}")
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    app.include_router(api_router)
    app.include_router(ui_router)
    return app

app = create_app()

if __name__ == "__main__":
    uvicorn.run("Schema.PresentationLayer.main:app", host="0.0.0.0", port=8505, reload=False)