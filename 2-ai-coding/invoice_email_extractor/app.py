import json
import os
import re
from datetime import datetime
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
APP_DIR = Path(__file__).resolve().parent
LOG_FILE = APP_DIR / "log.md"
SAMPLE_FILE = APP_DIR / "sample_invoices.txt"

DEFAULT_MODEL = "openai/gpt-oss-120b"
AVAILABLE_MODELS = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
]
MODEL = os.getenv("GROQ_MODEL", DEFAULT_MODEL)

st.set_page_config(page_title="Invoice Email Extractor", page_icon="🧾", layout="wide")

SYSTEM_PROMPT = """
You are an invoice data extraction assistant.
Extract only information explicitly present in the supplied email.
Respond with a single raw JSON object only. Do not wrap in markdown code fences or add extra text.
Required keys:
{
  "name": "person/customer name or Not found",
  "company_name": "company/vendor name or Not found",
  "payment": "billing amount including currency if stated, otherwise Not found",
  "invoice_number": "invoice/reference number or Not found",
  "due_date": "payment due date or Not found",
  "description": "brief description of what the invoice is for or Not found"
}
Never guess or calculate missing values.
"""

LOG_HEADER = (
    "# Invoice Extraction Log\n\n"
    "| Date & Time | Name | Company Name | Payment | Invoice Number | Due Date | Description |\n"
    "|---|---|---|---|---|---|---|\n"
)


def extract_json(content: str) -> dict:
    """Parse a JSON object, tolerating accidental markdown fences or extra text."""
    cleaned = content.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("The AI response did not contain a JSON object.")
    data = json.loads(cleaned[start : end + 1])
    required = ["name", "company_name", "payment", "invoice_number", "due_date", "description"]
    return {key: str(data.get(key, "Not found")).strip() or "Not found" for key in required}


def extract_invoice(email_text: str, api_key: str, selected_model: str) -> dict:
    client = Groq(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model=selected_model,
            temperature=0,
            max_completion_tokens=800,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Extract invoice details from this email:\n\n{email_text}"},
            ],
        )
    except Exception as exc:
        if "json_validate_failed" in str(exc) or "response_format" in str(exc).lower():
            response = client.chat.completions.create(
                model=selected_model,
                temperature=0,
                max_completion_tokens=800,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Extract invoice details from this email:\n\n{email_text}"},
                ],
            )
        else:
            raise

    raw_content = response.choices[0].message.content or ""
    if not raw_content.strip():
        raise ValueError("Model returned an empty response. Try switching models or shortening the email.")
    return extract_json(raw_content)


def ensure_log() -> Path:
    if not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0:
        LOG_FILE.write_text(LOG_HEADER, encoding="utf-8")
    return LOG_FILE


def append_log(record: dict) -> Path:
    log_path = ensure_log()
    safe = {
        k: str(record.get(k, "Not found")).replace("|", r"\|").replace("\r", " ").replace("\n", " ").strip()
        for k in ["name", "company_name", "payment", "invoice_number", "due_date", "description"]
    }
    timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    row = (
        f"| {timestamp} | {safe['name']} | {safe['company_name']} | "
        f"{safe['payment']} | {safe['invoice_number']} | {safe['due_date']} | {safe['description']} |\n"
    )
    with log_path.open("a", encoding="utf-8") as f:
        f.write(row)
    return log_path.resolve()


if "email_text_area" not in st.session_state:
    st.session_state["email_text_area"] = ""

st.title("🧾 Invoice Email Extractor")
st.caption("Extract key billing details from invoice emails using Groq AI. Saves logs to local log.md.")

with st.sidebar:
    st.header("Configuration")
    env_key = os.getenv("GROQ_API_KEY", "")
    api_key = st.text_input(
        "Groq API key",
        value=env_key,
        type="password",
        help="You can also store GROQ_API_KEY in a .env file. Never commit your key to GitHub.",
    )
    model_options = AVAILABLE_MODELS if MODEL in AVAILABLE_MODELS else [MODEL, *AVAILABLE_MODELS]
    selected_model = st.selectbox(
        "Model",
        options=model_options,
        index=model_options.index(MODEL),
        help="Set GROQ_MODEL in your .env file to change the default.",
    )
    st.caption(f"Active model: `{selected_model}`")
    st.caption(f"Local log file: `{LOG_FILE.resolve()}`")
    st.divider()
    st.markdown("**Local setup**")
    st.code("pip install -r requirements.txt\nstreamlit run app.py", language="bash")

tab_extract, tab_samples = st.tabs(["Extract invoice", "Sample emails"])

with tab_extract:
    st.subheader("Paste an invoice email")
    email_text = st.text_area(
        "Email content",
        height=240,
        key="email_text_area",
        placeholder="Paste the complete invoice email here...",
    )
    if st.button("Extract details", type="primary", use_container_width=False):
        if not api_key:
            st.error("Add your Groq API key in the sidebar or in your .env file.")
        elif not email_text.strip():
            st.warning("Paste an invoice email before extracting.")
        else:
            try:
                with st.spinner("Extracting invoice details..."):
                    result = extract_invoice(email_text.strip(), api_key.strip(), selected_model)
                st.session_state["latest_result"] = result
                st.success("Invoice details extracted successfully.")
            except Exception as exc:
                message = str(exc)
                if "rate_limit" in message.lower() or "429" in message:
                    st.error("Groq rate limit reached. Wait for the limit to reset, then try again.")
                elif "authentication" in message.lower() or "401" in message:
                    st.error("Groq authentication failed. Check that your API key is valid.")
                else:
                    st.error(f"Extraction failed: {message}")

    if "latest_result" in st.session_state:
        result = st.session_state["latest_result"]
        st.subheader("Extracted information")
        c1, c2, c3 = st.columns(3)
        c1.metric("Name", result["name"])
        c2.metric("Company", result["company_name"])
        c3.metric("Payment", result["payment"])
        left, right = st.columns(2)
        with left:
            st.write("**Invoice number:**", result["invoice_number"])
            st.write("**Due date:**", result["due_date"])
        with right:
            st.write("**Description:**", result["description"])
        if st.button("Save this result to log.md"):
            saved_path = append_log(result)
            st.success(f"Saved to local file: `{saved_path}`")

with tab_samples:
    st.subheader("Sample invoice emails")
    if SAMPLE_FILE.exists():
        sample_text = SAMPLE_FILE.read_text(encoding="utf-8")
        samples = [part.strip() for part in sample_text.split("\n---\n") if part.strip()]
        for index, sample in enumerate(samples, start=1):
            with st.expander(f"Sample invoice email {index}"):
                st.text(sample)
                if st.button(f"Use sample {index}", key=f"use_{index}"):
                    st.session_state["email_text_area"] = sample
                    st.rerun()
        st.download_button(
            "Download sample emails",
            data=sample_text,
            file_name="sample_invoices.txt",
            mime="text/plain",
        )
    else:
        st.info("No `sample_invoices.txt` file found in the app directory.")
