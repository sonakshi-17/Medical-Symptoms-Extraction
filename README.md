# Medical Symptom Extraction System

[![Live Demo](https://img.shields.io/badge/Live_Demo-Vercel-087f73?style=for-the-badge&logo=vercel&logoColor=white)](https://medical-symptom-extraction.vercel.app)

**Live demo:** [medical-symptom-extraction.vercel.app](https://medical-symptom-extraction.vercel.app)

A Python and NLTK-based NLP project that extracts symptoms from unstructured medical text and assigns preliminary risk categories. It is designed for early risk detection demos, triage-style preprocessing, and converting free-text complaints into structured healthcare insights.

## Features

- Extracts symptom mentions from free-text medical inputs.
- Uses tokenization, lemmatization, phrase matching, and negation detection.
- Categorizes each case as `Low`, `Moderate`, or `High` risk.
- Provides a desktop GUI for easy demonstration.
- Includes a responsive browser interface deployed on Vercel.
- Produces JSON output for downstream systems.
- Includes a CLI demo, unit tests, and sample input file.

## Project Structure

```text
.
- app.py
- app.js
- gui.py
- index.html
- README.md
- requirements.txt
- sample_inputs.txt
- styles.css
- symptom_extractor.py
- test_symptom_extractor.py
- vercel.json
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Optional NLTK resources for richer tokenization and lemmatization:

```bash
python -m nltk.downloader punkt wordnet omw-1.4
```

The extractor also includes safe fallbacks, so it can run without downloaded NLTK corpora.

## Run

Open the hosted web demo:

```text
https://medical-symptom-extraction.vercel.app
```

Run the browser interface locally:

```bash
python -m http.server 4173
```

Then open `http://localhost:4173`.

Open the desktop GUI:

```bash
python gui.py
```

Run the built-in console demo:

```bash
python app.py
```

Analyze one text input:

```bash
python symptom_extractor.py "Patient has fever, cough, and shortness of breath" --pretty
```

Analyze the sample file:

```bash
python symptom_extractor.py --file sample_inputs.txt --pretty
```

Run tests:

```bash
python -m unittest -v
```

## Example Output

```json
[
  {
    "input": "Patient has fever, cough, and shortness of breath",
    "risk_category": "High",
    "recommendation": "Seek urgent medical evaluation, especially if symptoms are sudden, severe, or worsening.",
    "symptoms": [
      {
        "symptom": "shortness of breath",
        "risk_level": "High",
        "evidence": "Patient has fever, cough, and shortness of breath",
        "negated": false
      }
    ]
  }
]
```

## How Risk Is Assigned

- `High`: red-flag symptoms such as chest pain, shortness of breath, seizure, confusion, slurred speech, or multiple moderate symptoms.
- `Moderate`: symptoms such as fever, vomiting, dizziness, wheezing, rash, or abdominal pain.
- `Low`: mild symptoms such as cough, headache, sore throat, nausea, or body aches.

This system is for preliminary assessment and educational use. It does not replace professional medical diagnosis.
