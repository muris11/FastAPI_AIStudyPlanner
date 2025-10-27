import os
import logging
import time
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from routers.plan import router as plan_router
from utils.logger import setup_logging

# Load environment variables
load_dotenv()

# Setup logging (modified for Vercel)
if not os.path.exists("logs"):
    os.makedirs("logs", exist_ok=True)

logger = logging.getLogger("planner")
if logger.handlers:
    pass  # Already configured
else:
    logger.setLevel(logging.INFO)
    fh = logging.FileHandler("logs/ai_engine.log")
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

app = FastAPI(title="AI Study Planner – FastAPI v2", version="0.2.0")

# CORS configuration
origins_str = os.getenv("CORS_ORIGINS", "https://aistudyplanner.getmuris.my.id")
origins = [o.strip() for o in origins_str.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

AI_TOKEN = os.getenv("AI_TOKEN", "").strip()

@app.middleware("http")
async def token_guard(request: Request, call_next):
    # Guard only for /plan/* if AI_TOKEN is set
    if AI_TOKEN and request.url.path.startswith("/plan/"):
        token = request.headers.get("X-AI-TOKEN", "")
        if token != AI_TOKEN:
            raise HTTPException(status_code=401, detail="Invalid AI token")
    start = time.time()
    resp = await call_next(request)
    dur = (time.time() - start) * 1000
    logging.getLogger("planner").info(f"{request.method} {request.url.path} -> {resp.status_code} ({dur:.1f} ms)")
    return resp

app.include_router(plan_router)

@app.get("/health")
def health():
    return {"ok": True}

# For Vercel serverless
@app.get("/")
def root():
    return {"message": "AI Study Planner API", "version": "2.0", "status": "running"}
