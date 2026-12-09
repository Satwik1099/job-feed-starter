cat > NOTES.md << 'EOF'
# Notes
- **What broke:** `min_years` took the last number (`nums[-1]`), so "0-2 yrs" was read as 2 and "1-3 years" as 3, which dropped valid fresher posts. `normalize_city` looked up aliases without lowercasing ("Bangalore" missed). `dedupe` keyed on raw strings, so case differences and `utm_*` URLs made duplicates.
- **Changed:** `min_years` uses the smallest number; `normalize_city` lowercases before the alias lookup; `dedupe` keys on trimmed/lowercased company+title+normalised city and also matches URLs with tracking params removed. Made helpers safe for missing fields.
- **Added:** `search(jobs, city, role_contains, fresher_only)` (dedupe -> fresher filter -> city/role match -> newest first) and a Flask `GET /jobs?city=&q=` in `app.py` (run: `pip install -r requirements.txt && python app.py`, port 8000).
- **Tests:** existing tests untouched; added `tests/test_search.py`; `pytest.ini` sets `pythonpath` so `pytest -q` works from the repo root.
- **Threw away:** a regex for "X-Y"/"X to Y" ranges (min of all numbers covers every format in the data) and FastAPI (Flask is enough for one endpoint).
EOF- **Frontend:** `index.html` (no build step), live at https://satwik1099.github.io/job-feed-starter/
