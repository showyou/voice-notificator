"""
browser-tts - REST API経由でブラウザ発話再生
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.websocket import router as websocket_router
from app.speak import router as speak_router

app = FastAPI(
    title="browser-tts API",
    description="REST API経由でブラウザ音声再生",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(websocket_router)
app.include_router(speak_router)


@app.get("/")
async def root():
    return {"message": "browser-tts API", "version": "1.0.0", "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
