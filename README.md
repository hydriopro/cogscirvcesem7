# Group Consensus & Individual Decision-Making (Psychology EL)

Streamlit app: project overview, research evidence, hypotheses and method, a participant survey portal, and a results dashboard.

**Team:** PANYAM CHETAN SAI ANIRV (1RV23ME079), VISHAL KUMAR SINGH (1RV23ME122)

## Files

| File | Purpose |
|---|---|
| `consensus_portal.py` | **Main app.** Info pages + portal + dashboard (with sample data) |
| `app.py` | Earlier, simpler version (experiment + admin analysis, no sample data). Optional |
| `requirements.txt` | Python dependencies |
| `responses.csv` | Created automatically on first run |

## Setup and run

Requires Python 3.9+.

```bash
pip install -r requirements.txt
streamlit run consensus_portal.py
```

The app opens at http://localhost:8501.

## Using it

1. **Overview / Research Evidence / Hypotheses & Method**: read-only information pages.
2. **Participant Portal**: give this page to participants. Each person is automatically assigned to the least-filled condition (Control, Low, Moderate or Strong consensus). A debrief explaining the predefined percentages is shown at the end.
3. **Dashboard**: password is `admin123` by default. Change it with an environment variable:
   ```bash
   # macOS / Linux
   ADMIN_PASSWORD=yourpassword streamlit run consensus_portal.py
   # Windows PowerShell
   $env:ADMIN_PASSWORD="yourpassword"; streamlit run consensus_portal.py
   ```

## Sample data

On first launch, `responses.csv` is filled with 80 **fabricated** sample participants (`source = sample`) so the dashboard has something to show. Real responses are saved as `source = live`.

- Use the toggle at the top of the dashboard to hide sample rows.
- Before collecting real data, **delete `responses.csv`** and restart if you want a clean file, or keep it and filter by `source`.
- Do not report sample results as findings.

## Customising

Edit the top of `consensus_portal.py`:
- `SC`: the 10 scenarios (id, domain, text, option A, option B)
- `COND`: consensus levels (number out of 10 shown as choosing the majority option)
- `RESEARCH`: the studies listed on the Research Evidence page

## Important notes

- `app.py` and `consensus_portal.py` write to the same `responses.csv` with **different columns**. Run only one of them, or delete `responses.csv` when switching.
- If deployed on Streamlit Community Cloud, `responses.csv` is wiped when the app restarts. Download the CSV from the dashboard regularly, or run locally while collecting data.
- Research summaries are paraphrased; check them against the original papers before citing.
- The experiment uses deception (predefined group opinions). Keep the debrief and get any approval your course requires.

- After changing scenarios or questions, delete `responses.csv` and restart to regenerate the sample data.
- A new **Findings** page writes up results (TL;DR + detailed). Its numbers are computed from the data, so they update automatically.
- Sample data is now 48 fabricated participants. Theme colours live in `.streamlit/config.toml`; keep that folder next to the app.
