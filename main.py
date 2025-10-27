import os, logging, time
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from routers.plan import router as plan_router

load_dotenv()

import logging
logger = logging.getLogger("planner")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    # Untuk localhost, log ke file. Untuk Vercel, log ke stdout.
    if os.environ.get("VERCEL", ""):
        handler = logging.StreamHandler()
    else:
        try:
            os.makedirs("logs", exist_ok=True)
            handler = logging.FileHandler("logs/ai_engine.log")
        except Exception:
            handler = logging.StreamHandler()
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    handler.setFormatter(fmt)
    logger.addHandler(handler)

app = FastAPI(title="AI Study Planner – FastAPI v2", version="0.2.0")

origins = os.getenv("CORS_ORIGINS","http://127.0.0.1:8000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

AI_TOKEN = os.getenv("AI_TOKEN","").strip()

@app.middleware("http")
async def token_guard(request: Request, call_next):
    # Guard only for /plan/* if AI_TOKEN is set
    if AI_TOKEN and request.url.path.startswith("/plan/"):
        token = request.headers.get("X-AI-TOKEN","")
        if token != AI_TOKEN:
            raise HTTPException(status_code=401, detail="Invalid AI token")
    start = time.time()
    resp = await call_next(request)
    dur = (time.time() - start)*1000
    logging.getLogger("planner").info(f"{request.method} {request.url.path} -> {resp.status_code} ({dur:.1f} ms)")
    return resp

app.include_router(plan_router)

@app.get("/health")
def health():
    return {"ok": True}
