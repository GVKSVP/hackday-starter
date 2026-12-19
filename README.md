# Golden Hour

A personal project, based on the Hackday 2.0 problem FIN04: Guided Golden-Hour Fraud Reporting Assistant.

Golden Hour helps a payment-fraud victim turn a confused story into a checked, copy-ready report.
It compares what the victim says with their bank SMS and payment screenshots, then asks only about
what is missing or doesn't match.

Live app: https://hackday-starter-m5va6nsxcvfnya3wcinar8.streamlit.app/

> Prototype for made-up data only. It does not file complaints and does not promise that money will be recovered.

## What it does

- Takes a typed or spoken story in English, Telugu or Hindi, plus SMS text and screenshots
- Finds every payment, including ones the victim forgot, and counts duplicates once
- Flags amounts that differ and shows where each payment was found
- Prepares an English report, a script for the 1930 call, and next steps for the type of scam
- Reads the questions and steps aloud

## How it works

| Step | Done by |
|---|---|
| Hide OTPs, PINs, passwords and card numbers in typed text | Python rules |
| Read the story and SMS | Gemini Flash-Lite, with Groq (`openai/gpt-oss-20b`) as backup |
| Turn speech into text | Groq (`whisper-large-v3`) |
| Read screenshots | Gemini Flash-Lite |
| Match payments, add totals, write the report | Python, no AI |
| Read text aloud | edge-tts |

Transaction IDs from typed text are kept only if they appear in that text, and SMS amounts and dates
are checked against the message itself.

## Privacy

The app has no database and saves nothing. Typed text is masked before it is sent to Google or Groq, but masking
can miss unusual formats. Screenshots and recordings are sent to Google and Groq without masking.
The Listen buttons send the text they read, including amounts and bank names, to Microsoft's voice service.

## Run it

```
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\python -m streamlit run app.py
```

Add `GROQ_API_KEY` and `GEMINI_API_KEY` to `.streamlit/secrets.toml`.

## Tests

- `python test_fraud.py` checks masking, matching and totals without AI
- `python evaluate.py gemini` (or `groq`) runs 20 made-up cases and saves every result, right or wrong

The last full run on Gemini got all 20 right. The same cases were used to find and fix errors, so this
does not show real-world accuracy.
