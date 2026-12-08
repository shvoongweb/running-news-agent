# -*- coding: utf-8 -*-
"""זיכרון ידיעות שכבר פורסמו - כדי ששלוש המהדורות היומיות לא יחזרו על עצמן."""
import json
import os
from datetime import datetime, timedelta, timezone

SEEN_PATH = "seen.json"
KEEP_DAYS = 5  # כמה ימים לשמור כתובת בזיכרון לפני ניקוי


def load_seen():
    """dict של url -> זמן פרסום (ISO), אחרי ניקוי רשומות ישנות."""
    if not os.path.exists(SEEN_PATH):
        print("[seen] אין זיכרון קודם - מהדורה ראשונה")
        return {}
    try:
        with open(SEEN_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError) as ex:
        print(f"[seen] קובץ לא קריא ({ex}) - מתחילים מחדש")
        return {}
    cutoff = (datetime.now(timezone.utc) - timedelta(days=KEEP_DAYS)).isoformat()
    fresh = {u: t for u, t in data.items() if t >= cutoff}
    print(f"[seen] {len(fresh)} כתובות בזיכרון (נוקו {len(data) - len(fresh)})")
    return fresh


def save_seen(seen, new_urls):
    """מוסיף את כתובות המהדורה הנוכחית ושומר."""
    now = datetime.now(timezone.utc).isoformat()
    added = 0
    for u in new_urls:
        if u and u not in seen:
            seen[u] = now
            added += 1
    try:
        with open(SEEN_PATH, "w", encoding="utf-8") as f:
            json.dump(seen, f, ensure_ascii=False, indent=1)
        print(f"[seen] נשמרו {added} כתובות חדשות (סה\"כ {len(seen)})")
    except OSError as ex:
        print(f"[seen] שמירה נכשלה: {ex}")
