# Invoice Email Extractor

A local Streamlit application that uses the Groq API to extract structured billing information from invoice emails.

## Features
- Paste an invoice email and extract customer name, company, payment amount, invoice number, due date, and description.
- Uses a structured JSON response from Groq.
- Saves approved extraction results to `log.md`.
- Includes five sample invoice emails.
- Runs locally in your browser through Streamlit.

## Requirements
- Python 3.10 or newer
- A Groq API key

## Setup on Windows (VS Code)

1. Extract the ZIP file.
2. Open the extracted `invoice_email_extractor` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

6. Create your environment file:
   - Make a copy of `.env.example`.
   - Rename the copy to `.env`.
   - Open `.env` and replace `your_groq_api_key_here` with your real Groq API key.
   - Keep `.env` private. Do not upload it to GitHub.

7. Start the app:

   ```powershell
   streamlit run app.py
   ```

8. Streamlit will open the app in your browser, usually at `http://localhost:8501`.

## How to use
1. Open **Extract invoice**.
2. Paste the text of an invoice email.
3. Select **Extract details**.
4. Review the extracted values.
5. Select **Save this result to log.md** to append the result to the local log.

## Project structure

```text
invoice_email_extractor/
├── app.py
├── sample_invoices.txt
├── log.md
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Notes
- The app sends the email text you paste to Groq for processing. Do not submit sensitive information unless you are permitted to share it with the service.
- AI extraction can make mistakes. Verify amounts, names, and due dates against the original email before using them.
- A Groq API key and available API quota are required for extraction. The sample emails are examples; they are not automatically sent to the API.
- The app makes one API request each time you select **Extract details**. It does not automatically process all five samples.
