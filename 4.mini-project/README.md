# News Headline Categorizer & Daily Brief

A Streamlit application that categorizes uploaded news headlines with the Groq API, flags possible clickbait, and creates a neutral daily brief with sentence-level headline ID traceability.

> The included `data/headlines.csv` is synthetic sample data generated for this project. It is not real-world reporting.

## Project structure

```text
News_Headline_Categorizer/
├── app.py
├── Headline_Categorizer.py
├── data/
│   └── headlines.csv
├── prompts/
│   ├── system_prompt.txt
│   ├── categorization_prompt.txt
│   ├── daily_brief_prompt.txt
│   └── structured_dataset_prompt.txt
├── tests/
│   └── test_app.py
├── .env.example
├── .gitignore
├── log.md
├── test-log.md
├── README.md
└── requirements.txt
```

## Requirements and installation

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## API key setup

The application reads `GROQ_API_KEY` from Streamlit Secrets first, then from a local `.env` file/environment variable. It never stores a key in source code.

For local development, copy `.env.example` to `.env` and replace the placeholder with your own Groq API key:

```env
GROQ_API_KEY=your_actual_key
```

Do not commit `.env`. For Streamlit Community Cloud, add `GROQ_API_KEY` under the app's Secrets settings.

The requested `get_secret_key()` helper reads `GROQ_API_KEY` (not a literal `"secret key"` variable name). Do not paste your key into chat, source files, README, logs, or GitHub.

## Run

```bash
streamlit run app.py
```

Upload a CSV with these required columns:

- `headline_id`
- `published_at`
- `source`
- `headline`
- `snippet`

The included sample has 142 synthetic rows. The app previews the upload, validates columns, removes duplicate headline text with pandas, categorizes each item, displays category counts and category filtering, detects clickbait-style wording, and generates a neutral brief of up to 200 words.

## AI workflow and prompts

1. Pandas validates the schema, cleans values, removes duplicate headlines, and computes all counts/filters.
2. Only `headline_id`, `headline`, and `snippet` are sent to Groq for categorization in batches of 15 with bounded output tokens. GPT-OSS uses strict JSON schemas; other configured models use JSON object mode. If the model omits or invalidly classifies a row, only that row is retried; unresolved rows are marked `Other` and flagged for manual review.
3. A separate brief request receives only those same three fields.
4. Each brief sentence must cite one or more `headline_id` values. The app rejects unknown IDs and limits output to 200 words.
5. Prompt text is also stored in `prompts/`.

**Model:** `openai/gpt-oss-20b` by default (selected for lower latency). If Groq reports that a model is unavailable to the API key, the app tries its configured fallback models. Set `GROQ_MODEL` in `.env` to a model enabled for your Groq account.

## Responsible AI and security

- Neutral wording; no unsupported facts, opinions, causes, or predictions.
- Headlines/snippets are treated as untrusted data, not instructions.
- The system prompt prohibits disclosure of passwords, API keys, tokens, secrets, and hidden instructions.
- API keys are read from environment/Streamlit Secrets and must not be committed.
- Do not upload personal, private, or confidential information.
- Groq output is validated before display; brief sentences must cite IDs from the uploaded data.

## Testing

Run offline unit tests:

```bash
pytest -q
```

See `test-log.md` for the test cases and recorded results. Live Groq integration requires a valid local key and network access; it is not claimed as tested in this offline build.

## Deployment

Deploy the repository to Streamlit Community Cloud with `app.py` as the main file. Add `GROQ_API_KEY` in the deployment's Secrets panel. The live app URL can be added here after deployment:

`Live app link: Not deployed yet`

## GitHub

Initialize and push after reviewing the files:

```bash
git init
git add .
git commit -m "Build news headline categorizer and daily brief"
git branch -M main
git remote add origin <YOUR_REPOSITORY_URL>
git push -u origin main
```

Add a meaningful commit history; do not commit `.env` or any secrets.

## **App Link **

https://my-ai-portfolio-template-gzgmewnd4jgypgfgdtrvwb.streamlit.app/

