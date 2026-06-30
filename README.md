# Multi-Model Comparison Tool

A Streamlit app for comparing responses from multiple large language models side by side. Send one prompt to several models through OpenRouter, then compare their answers, latency, token usage, and estimated cost in a clean dashboard.

## What this project does

This app lets you:
- submit a single question or prompt
- send it to multiple models at once
- compare the generated answers side by side
- view approximate latency and cost for each response
- quickly switch the model set by updating the configuration in the backend code

## Features

- Modern Streamlit UI with a polished, responsive layout
- Supports multiple OpenRouter-backed models
- Displays per-model output, latency, and estimated cost
- Includes a simple CLI preview mode for terminal-based testing

## Tech stack

- Python 3.10+
- Streamlit
- OpenAI Python SDK
- python-dotenv

## Project structure

```text
.
├── app.py          # Streamlit frontend UI
├── main.py         # OpenRouter API integration and model logic
├── requirements.txt
├── spec.MD         # Project specification / planning notes
└── Teddy.png       # App image asset
```

## Prerequisites

Before running the app, make sure you have:
- Python installed
- an OpenRouter API key

## Installation

1. Clone the repository
2. Open the project folder
3. Create and activate a virtual environment

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root with your OpenRouter API key:

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

## Running the app

### Streamlit UI

```powershell
streamlit run app.py
```

This opens the comparison interface in your browser.

### CLI preview

You can also run the backend logic directly:

```powershell
python main.py
```

This prints a simple terminal-based comparison of the configured models.

## Notes

- Pricing shown in the app is estimated and based on the values configured in the code.
- The current model list is defined in [main.py](main.py) and can be adjusted as needed.
- Keep your API key private and do not commit your `.env` file to GitHub.

## Next steps

You can extend this project by:
- adding more models
- supporting multi-turn conversations
- saving comparisons for later review
- adding export options for results
