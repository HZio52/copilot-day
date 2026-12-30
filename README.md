# Mixlab — Idea Collision Studio

Mixlab turns two everyday ingredients into a small, buildable product concept. Bring a thing you love, add a friction worth smoothing out, choose a vibe and a build scope, then leave with a concept card, a 30-second demo, and a first-build checklist.

The recipe engine is deterministic and runs locally. No account, API key, or external service is needed.

## Run it

```bash
python -m venv .venv
```

Activate the virtual environment, then install and launch:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Try a fusion

1. Keep the starter pair or enter a spark and a friction of your own.
2. Pick the product's vibe and how ambitious the first build should be.
3. Mix the ideas, explore the demo and feature outline, and download the build card as Markdown.

## Deploy

Create a new app in [Streamlit Community Cloud](https://share.streamlit.io/), select this repository and `app.py`, and deploy. The dependency is declared in `requirements.txt`.
