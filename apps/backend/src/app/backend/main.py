from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.app.backend.controllers import auth_controller, gacha_controller

app = FastAPI(title="GameQA HTTP Server", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_controller.router)
app.include_router(gacha_controller.router)

@app.get("/")
def root():
    return {"ok": True, "service": "GameQA HTTP Server"}