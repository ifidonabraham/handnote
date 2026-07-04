HandNote — MVP

This repository contains a small Kivy-based MVP for a student "notebook" app with drawn strokes, typed input, suggestion bar, WordNet definitions, and a chatbot stub.

Files
- `main.py` — Kivy app (ruled page, drawing, typing, suggestions, definitions, simple "fill to lines").
- `data/words.txt` — optional extra words/phrases for suggestions.
- `requirements.txt` — recommended Python packages.

Quick start (desktop / Windows PowerShell)

1. Create a virtual environment and activate it:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the app:

```powershell
python main.py
```

One-time NLTK data setup

If the app prompts about missing WordNet data, run the following in Python once:

```python
import nltk
nltk.download('wordnet')
nltk.download('omw-1.4')
```

Packaging for Android

Use Buildozer (Linux/WSL) and include `kivy,nltk,wordfreq,plyer` and optional `vosk` in `buildozer.spec`.

License & credits

- Definitions: WordNet (NLTK)
- Word suggestions: wordfreq
- Wiktionary (CC BY-SA 3.0) may be added later — include attribution in Credits screen.
