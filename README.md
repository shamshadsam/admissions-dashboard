# Admissions Dashboard — VS Code Project

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

Put `Assignment_2.xlsx` in this same folder.

## Files

- **analysis.py** — step-through EDA script. In VS Code, right-click → "Run Current File in Interactive Window",
  then run each `# %%` block with `Shift+Enter` like a notebook.
- **app.py** — the actual interactive dashboard. Run:
  ```bash
  streamlit run app.py
  ```
  This opens a browser tab with live filters (Team / School / Programme), KPIs, and charts.
  You can also upload a different Excel export through the sidebar without touching code.

## Extending it

- Add a new chart: copy one of the `col = st.columns(...)` blocks in `app.py`, change the `groupby` column.
- Add a new KPI: add a `c.metric("Label", value)` line.
- Everything reads straight from the DataFrame `f` (the filtered data), so any pandas operation you already know works here.
