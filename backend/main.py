from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import news, chat, interactions
app = FastAPI(title="Virtual News Anchor API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://localhost:5175"], allow_methods=["*"], allow_headers=["*"])
app.include_router(news.router)
app.include_router(chat.router)
app.include_router(interactions.router)
@app.get("/health")
async def health():
    return {"status": "ok"}
