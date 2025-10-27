def coach_for_task(t):
    hours = max(t.estimated_effort_hours or 1.0, 0.5)
    chunk_h = 45/60.0
    # compute 2-5 blocks
    n = int(round(hours/chunk_h))
    n = max(2, min(5, n))
    steps = ["Riset", "Outline", "Menulis", "Revisi", "Proofreading"]
    tips = [
        "Matikan notifikasi selama sesi fokus.",
        "Gunakan timer 45 menit + istirahat 10 menit.",
        "Mulai dari bagian paling sulit terlebih dahulu.",
        "Ringkas 3 kalimat di akhir sesi."
    ]
    blocks = []
    for i in range(n):
        blocks.append({
            "block": i+1,
            "activity": steps[i] if i < len(steps) else "Menulis",
            "duration_minutes": 45,
            "tip": tips[i % len(tips)]
        })
    return {
        "title": getattr(t, "title", "Sesi Belajar"),
        "suggested_blocks": blocks,
        "note": "Sesuaikan jumlah blok jika jadwal padat."
    }
