# GOVCONNECT AI prototype

## Run locally
1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Run `pip install -r requirements.txt`.
4. Run `streamlit run app.py`.

## Included
- English, Telugu and Hindi interface labels
- Question input and keyword-based scheme matching
- Scheme detail, eligibility, document and next-step sections
- Official portal link hand-off

## Important
The records in `data/schemes.json` are illustrative placeholders, NOT verified government schemes or eligibility rules. Before public use, replace them with 10–15 current records checked against official Telangana department sources. Add each source URL and last-verified date.

This MVP does not use an LLM yet, does not submit applications and does not determine official eligibility. Do not commit API keys or personal data to GitHub.
