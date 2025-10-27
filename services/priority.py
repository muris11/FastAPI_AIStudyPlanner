from datetime import datetime

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def score_task(t, now: datetime):
    # urgency based on hours to due
    if t.due_at is None:
        hours_until = 9999.0
    else:
        hours_until = (t.due_at - now).total_seconds() / 3600.0
    urgency = 1.2 if hours_until <= 0 else clamp(72.0/(hours_until+1.0), 0.0, 1.2)
    importance = clamp((t.weight_pct or 0)/40.0, 0.0, 1.0)
    difficulty = 0.2 + 0.2 * ((t.difficulty or 3) - 1)  # 1..5 -> 0.2..1.0
    comp = t.competency_self or 3
    competency_gap = (6 - comp) / 5.0

    P = 0.4*urgency + 0.3*importance + 0.2*difficulty + 0.1*competency_gap
    p_final = clamp(P*100.0, 0.0, 120.0)

    # human-readable explain
    due_text = "tanpa deadline" if t.due_at is None else (f"~{int(hours_until)} jam lagi" if hours_until>=0 else f"terlambat {int(abs(hours_until))} jam")
    explain = f"Prioritas ditentukan oleh: deadline {due_text} (urgency {urgency:.2f}), bobot {t.weight_pct}% (importance {importance:.2f}), kesulitan {t.difficulty}/5 (difficulty {difficulty:.2f}), dan kompetensi {t.competency_self}/5 (gap {competency_gap:.2f})."

    return {
        "components": {
            "urgency": round(urgency,3),
            "importance": round(importance,3),
            "difficulty": round(difficulty,3),
            "competency_gap": round(competency_gap,3),
            "p_final": round(p_final,1),
        },
        "explain": explain
    }
