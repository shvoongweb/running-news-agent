# -*- coding: utf-8 -*-
"""תזמור הצינור: איסוף ← Gemini ← תמונה ← HTML ← טלגרם."""
import sys

from fetch_news import fetch_all
from summarize import summarize
from image_search import find_image, from_source
from build_html import build_html
from telegram_post import post_to_telegram, post_note
from seen import load_seen, save_seen


def main():
    items = fetch_all()
    if not items:
        print("[main] אין ידיעות חדשות מאז המהדורה הקודמת")
        try:
            post_note("🏃 <b>חדשות עולם הריצה</b>\n\nאין ידיעות חדשות מאז המהדורה הקודמת. נתראה במהדורה הבאה.")
        except Exception as ex:
            print(f"[main] שליחת הודעת -אין חדש- נכשלה: {ex}")
        return

    feature, stories = summarize(items)
    if not feature and not stories:
        print("[main] Gemini לא החזיר תוכן - מסיימים")
        sys.exit(1)

    # תמונה: עדיפות עליונה לצילום מהכתבה במקור (אמיתי, מהיום),
    # ורק אם אין - נופלים לוויקישיתוף/Pexels לפי מילת מפתח.
    by_url = {it["url"]: it for it in items if it.get("url")}
    src_url = ((feature or {}).get("source_url")
               or (stories[0].get("source_url") if stories else ""))
    src_name = ((feature or {}).get("source_name")
                or (stories[0].get("source_name") if stories else ""))
    src_item = by_url.get(src_url)

    img_bytes = img_name = img_credit = img_url = None
    if src_item and src_item.get("image"):
        img_bytes, img_name, img_credit, img_url = from_source(src_item["image"], src_name)

    if not img_bytes:
        keyword = ((feature or {}).get("image_keyword")
                   or (stories[0].get("image_keyword") if stories else "")
                   or "marathon runners race")
        img_bytes, img_name, img_credit, img_url = find_image(keyword)

    html_path, date_str = build_html(feature, stories, img_url, img_credit or "")

    try:
        post_to_telegram(feature, stories, date_str, html_path,
                         img_bytes, img_name, img_credit or "")
    except Exception as ex:
        print(f"[main] שליחת טלגרם נכשלה: {ex}")
        sys.exit(1)

    published = [(feature or {}).get("source_url")] + [s.get("source_url") for s in stories]
    save_seen(load_seen(), [u for u in published if u])

    print("[main] הצינור הסתיים בהצלחה ✓")


if __name__ == "__main__":
    main()
