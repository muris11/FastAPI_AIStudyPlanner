import os, logging, time
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from routers.plan import router as plan_router
from utils.logger import setup_logging

load_dotenv()
setup_logging()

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
