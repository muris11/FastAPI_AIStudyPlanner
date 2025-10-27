from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from services.priority import score_task
from services.scheduler import build_schedule
from services.coach import coach_for_task

router = APIRouter(prefix="/plan", tags=["planner"])

class TaskIn(BaseModel):
    id: int
    due_at: Optional[datetime] = None
    weight_pct: int = 0
    difficulty: int = 3
    competency_self: int = 3
    estimated_effort_hours: float = 1.0
    p_final: Optional[float] = None
    effort_hours: Optional[float] = None

class ScoreIn(BaseModel):
    timezone: str = "Asia/Jakarta"
    tasks: List[TaskIn]
    now: datetime

class Slot(BaseModel):
    start: datetime
    end: datetime

class Prefs(BaseModel):
    chunk_minutes: int = 45
    break_minutes: int = 10
    max_blocks_per_day: int = 4

class ScheduleIn(BaseModel):
    timezone: str = "Asia/Jakarta"
    free_slots: List[Slot]
    tasks: List[TaskIn]
    chunk_minutes: int = 45
    break_minutes: int = 10
    max_blocks_per_day: int = 4

class ReplanUser(BaseModel):
    user_id: int
    tasks: List[TaskIn] = Field(default_factory=list)
    free_slots: List[Slot] = Field(default_factory=list)
    prefs: Optional[Prefs] = None

class ReplanIn(BaseModel):
    timezone: str = "Asia/Jakarta"
    users: List[ReplanUser]

@router.post("/score")
def score(payload: ScoreIn):
    out = []
    for t in payload.tasks:
        components = score_task(t, now=payload.now)
        out.append({"id": t.id, **components})
    return {"scores": out}

@router.post("/schedule")
def schedule(payload: ScheduleIn):
    plan, warnings = build_schedule(
        tasks=payload.tasks,
        free_slots=payload.free_slots,
        chunk_minutes=payload.chunk_minutes,
        break_minutes=payload.break_minutes,
        max_blocks_per_day=payload.max_blocks_per_day,
    )
    return {"plan": plan, "warnings": warnings}

@router.post("/coach")
def coach(payload: TaskIn):
    return coach_for_task(payload)

@router.post("/replan")
def replan(payload: ReplanIn):
    results = []
    for u in payload.users:
        plan, warnings = build_schedule(
            tasks=u.tasks,
            free_slots=u.free_slots,
            chunk_minutes=(u.prefs.chunk_minutes if u.prefs else 45),
            break_minutes=(u.prefs.break_minutes if u.prefs else 10),
            max_blocks_per_day=(u.prefs.max_blocks_per_day if u.prefs else 4),
        )
        results.append({"user_id": u.user_id, "plan": plan, "warnings": warnings})
    return {"results": results}
