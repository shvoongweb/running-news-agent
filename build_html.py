# -*- coding: utf-8 -*-
"""שלב 3: בניית כתבת HTML יומית (עברית, RTL) לתיקיית docs/ עבור GitHub Pages."""
import html
import os
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from config import BRAND_TITLE, BRAND_EMOJI

DOCS_DIR = "docs"
IL_TZ = ZoneInfo("Asia/Jerusalem")  # מטפל אוטומטית בשעון קיץ/חורף
EDITION_NAMES = {1: "מהדורת בוקר", 2: "מהדורת צהריים", 3: "מהדורת ערב"}


def _edition_num(hour):
    """מספר המהדורה לפי שעת ההרצה בישראל."""
    if hour < 11:
        return 1
    if hour < 17:
        return 2
    return 3


def _archive_label(fname):
    """טקסט ידידותי לארכיון מתוך שם הקובץ."""
    stem = fname[:-5]
    parts = stem.rsplit("-", 1)
    if len(parts) == 2 and parts[1].isdigit() and int(parts[1]) in EDITION_NAMES:
        try:
            d = datetime.strptime(parts[0], "%Y-%m-%d").strftime("%d.%m.%Y")
        except ValueError:
            d = parts[0]
        return f"{d} · {EDITION_NAMES[int(parts[1])]}"
    try:
        return datetime.strptime(stem, "%Y-%m-%d").strftime("%d.%m.%Y")
    except ValueError:
        return stem

CSS = """
body{font-family:'Segoe UI',Arial,sans-serif;direction:rtl;background:#f5f6fa;margin:0;color:#1a1a2e}
.wrap{max-width:760px;margin:0 auto;padding:24px 16px}
header{background:linear-gradient(135deg,#ff6b35,#1a1a2e);border-radius:14px;padding:28px 24px;color:#fff;text-align:center}
header h1{margin:0;font-size:1.9em}header .date{opacity:.85;margin-top:6px}
article{background:#fff;border-radius:12px;padding:20px 22px;margin-top:16px;box-shadow:0 1px 4px rgba(0,0,0,.08)}
article h2{margin:0 0 10px;font-size:1.25em;color:#16213e}
article p{line-height:1.7;margin:0 0 12px}
.src a{color:#0f3460;font-weight:600;text-decoration:none}
.lead{border-right:5px solid #ff6b35}
.feature h2{font-size:1.5em}
.feature .lead-p{font-size:1.08em;font-weight:600;color:#0f3460}
.feature h3{font-size:1.05em;color:#0f3460;margin:18px 0 8px;border-bottom:2px solid #ff6b35;padding-bottom:4px;display:inline-block}
.feature ul{margin:0;padding-right:20px;line-height:1.9}
.matters{background:#fff4ef;border-radius:10px;padding:12px 14px;margin-top:14px}
.matters p{margin:0}
.brief-title{font-size:1.2em;color:#16213e;margin:24px 0 0;text-align:center}
footer{text-align:center;color:#888;font-size:.85em;padding:20px 0}
nav.arch{text-align:center;margin-top:10px}nav.arch a{color:#0f3460;margin:0 8px}
"""


def _esc(s):
    return html.escape(s or "")


def _feature_block(f):
    """הכתבה הראשית של היום."""
    if not f:
        return ""
    parts = [f'<article class="lead feature"><h2>{_esc(f.get("title_he"))}</h2>']
    if (f.get("lead_he") or "").strip():
        parts.append(f'<p class="lead-p">{_esc(f["lead_he"].strip())}</p>')
    for para in (f.get("body_he") or "").split("\n\n"):
        if para.strip():
            parts.append(f"<p>{_esc(para.strip())}</p>")
    if f.get("key_facts_he"):
        parts.append("<h3>📊 עובדות המפתח</h3><ul>")
        parts.extend(f"<li>{_esc(x)}</li>" for x in f["key_facts_he"][:4])
        parts.append("</ul>")
    if (f.get("why_it_matters_he") or "").strip():
        parts.append(f'<div class="matters"><p><b>🔎 למה זה חשוב:</b> '
                     f'{_esc(f["why_it_matters_he"].strip())}</p></div>')
    parts.append(
        f'<p class="src">🔗 <a href="{_esc(f.get("source_url"))}" target="_blank" rel="noopener">'
        f'{_esc(f.get("source_name"))}</a></p></article>'
    )
    return "".join(parts)


def _hero(image_url, credit):
    if not image_url:
        return ""
    return (
        f'<figure style="margin:16px 0 0"><img src="{_esc(image_url)}" alt="" '
        f'style="width:100%;border-radius:12px;display:block">'
        f'<figcaption style="color:#888;font-size:.8em;text-align:left;margin-top:4px">{_esc(credit)}</figcaption></figure>'
    )


def build_page(feature, stories, date_str, image_url=None, image_credit=""):
    blocks = [_feature_block(feature)]
    if feature and stories:
        blocks.append('<h2 class="brief-title">⚡ שאר ההיליטים של עולם הריצה</h2>')
    for i, s in enumerate(stories, 1):
        cls = "lead" if (not feature and i == 1) else ""
        blocks.append(
            f'<article class="{cls}"><h2>{i}. {_esc(s.get("title_he"))}</h2>'
            f'<p>{_esc(s.get("paragraph_he"))}</p>'
            f'<p class="src">🔗 <a href="{_esc(s.get("source_url"))}" target="_blank" rel="noopener">'
            f'{_esc(s.get("source_name"))}</a></p></article>'
        )
    return f"""<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_esc(BRAND_TITLE)} - {date_str}</title><style>{CSS}</style></head>
<body><div class="wrap">
<header><h1>{BRAND_EMOJI} {_esc(BRAND_TITLE)}</h1><div class="date">{date_str}</div></header>
{_hero(image_url, image_credit)}
{''.join(blocks)}
<nav class="arch"><a href="index.html">הכתבה האחרונה</a> · <a href="archive.html">ארכיון</a></nav>
<footer>נוצר אוטומטית · הסיכומים בניסוח מקורי, קישור למקור בכל ידיעה</footer>
</div></body></html>"""


def _rebuild_archive():
    files = sorted(
        f for f in os.listdir(DOCS_DIR)
        if f.endswith(".html") and f not in ("index.html", "archive.html")
    )
    links = "".join(
        f'<article><p class="src"><a href="{f}">📰 {_archive_label(f)}</a></p></article>'
        for f in reversed(files)
    )
    page = f"""<!DOCTYPE html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><title>ארכיון - {_esc(BRAND_TITLE)}</title>
<style>{CSS}</style></head><body><div class="wrap">
<header><h1>{BRAND_EMOJI} ארכיון {_esc(BRAND_TITLE)}</h1></header>{links}
<nav class="arch"><a href="index.html">הכתבה האחרונה</a></nav></div></body></html>"""
    with open(os.path.join(DOCS_DIR, "archive.html"), "w", encoding="utf-8") as f:
        f.write(page)


def build_html(feature, stories, image_url=None, image_credit=""):
    il_now = datetime.now(IL_TZ)
    edition = _edition_num(il_now.hour)
    date_str = f"{il_now.strftime('%d.%m.%Y')} · {EDITION_NAMES[edition]}"
    file_date = il_now.strftime("%Y-%m-%d")

    os.makedirs(DOCS_DIR, exist_ok=True)
    page = build_page(feature, stories, date_str, image_url, image_credit)

    daily_path = os.path.join(DOCS_DIR, f"{file_date}-{edition}.html")
    for path in (daily_path, os.path.join(DOCS_DIR, "index.html")):
        with open(path, "w", encoding="utf-8") as f:
            f.write(page)
    _rebuild_archive()

    print(f"[html] נכתבו {daily_path} + index.html + archive.html")
    return daily_path, date_str
