# WidgetCo Incident WarRoom API

## Quickstart

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API loads artifacts from `WidgetCo_Handouts` at repository root and exposes:

- `GET /api/status` – ingestion status summary.
- `GET /api/events` – enriched event list with risk scores and MITRE mappings.
- `GET /api/timeline` – ordered timeline entries for the Temporal Hologram.
- `GET /api/graph` – compromise graph (nodes + edges).
- `GET /api/iocs` – deduplicated IOC inventory.
- `GET /api/report` – auto-generated DFIR report payload.
- `GET /api/stylometry` – campaign fingerprint heuristics.
- `POST /api/scale/start` & `/stop` – simulated replay harness.

Artifacts:
- The loader ingests `.csv` or `.xlsx` tables, `.eml` mails, and ransom note `.txt` files recursively under `WidgetCo_Handouts`.
- IOC extraction, rule scoring, and stylometry are computed on startup; use `POST /api/reload` after modifying artifacts.
