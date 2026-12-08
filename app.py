"""Minimal Vercel entrypoint: serves the latest VoxFin pulse (read-only).

The full interactive app is streamlit_app.py (run locally / on Streamlit Cloud).
Vercel cannot host Streamlit, so this serves data/latest_pulse.json as a page and JSON.
"""
import html
import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="VoxFin Intelligence")
DATA = Path(__file__).parent / "data" / "latest_pulse.json"


def _load():
    with open(DATA, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/pulse")
def pulse_json():
    return JSONResponse(_load())


@app.get("/", response_class=HTMLResponse)
def home():
    d = _load()
    p = d.get("payload", {}) or {}
    e = lambda x: html.escape(str(x))
    themes = "".join(
        f"<li><b>{e(t.get('name', ''))}</b><br><small>{e(t.get('description', t.get('summary', '')))}</small></li>"
        if isinstance(t, dict) else f"<li>{e(t)}</li>"
        for t in (p.get("themes") or [])
    )
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>VoxFin Intelligence</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;line-height:1.5}}</style></head>
<body><h1>VoxFin Intelligence</h1>
<p><small>Latest pulse generated {e(d.get('generated_at', ''))} &middot; {len(d.get('reviews', []))} reviews analysed</small></p>
<h2>Summary</h2><p>{e(p.get('summary', ''))}</p>
<h2>Themes</h2><ul>{themes}</ul>
<p><a href="/api/pulse">Raw JSON</a></p></body></html>"""
