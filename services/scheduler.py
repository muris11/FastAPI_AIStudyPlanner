from datetime import timedelta
from typing import List, Tuple

def split_slot(start, end, chunk_minutes, break_minutes):
    blocks = []
    cur = start
    while cur < end:
        blk_end = min(cur + timedelta(minutes=chunk_minutes), end)
        blocks.append((cur, blk_end))
        cur = blk_end + timedelta(minutes=break_minutes)
    return blocks

def build_schedule(tasks, free_slots, chunk_minutes=45, break_minutes=10, max_blocks_per_day=4):
    # tasks: list of pydantic TaskIn; sort by p_final desc
    tasks_sorted = sorted(tasks, key=lambda x: (x.p_final or 0), reverse=True)
    plan = []
    warnings = []
    day_usage = {}

    for t in tasks_sorted:
        need_min = int(((t.effort_hours or t.estimated_effort_hours or 1.0) * 60))
        assigned = 0
        for s in free_slots:
            day_key = s.start.date().isoformat()
            if day_usage.get(day_key,0) >= max_blocks_per_day:
                continue
            blocks = split_slot(s.start, s.end, chunk_minutes, break_minutes)
            for (st, en) in blocks:
                if day_usage.get(day_key,0) >= max_blocks_per_day:
                    break
                if need_min <= 0:
                    break
                dur = int((en - st).total_seconds()/60)
                take = min(dur, need_min, chunk_minutes)
                plan.append({
                    "task_id": t.id,
                    "start": st.isoformat(),
                    "end": (st + timedelta(minutes=take)).isoformat()
                })
                day_usage[day_key] = day_usage.get(day_key,0) + 1
                need_min -= take
                assigned += take
            if need_min <= 0:
                break
        if need_min > 0:
            warnings.append({"task_id": t.id, "message": "Slot tidak cukup sebelum due date"})
    return plan, warnings
