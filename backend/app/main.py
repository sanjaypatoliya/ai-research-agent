from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import chat, conversations

app = FastAPI(title="AI Research Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(conversations.router)


@app.get("/health")
def health():
    return {"status": "ok"}
