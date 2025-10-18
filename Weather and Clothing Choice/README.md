# PH Weather Clothing (IMODSIM Project)

This small app suggests what clothes to wear for your city in the Philippines. It checks the weather and shows product‑style photos of the clothing (no people in the pics).

## What you need

- Python 3.10 or newer
- API keys (put them in `app/config.py`):
	- OpenWeather API key
	- Google Custom Search (CSE) API key and CSE ID (for clothing images)
- A `province_cities.json` file in the project folder

## Set up (Windows PowerShell)

```powershell
python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; pip install -r requirements.txt
```

Open `app/config.py` and paste your keys. Example fields you’ll see:

- `OPENWEATHER_API_KEY = "..."`
- `GOOGLE_CSE_API_KEY = "..."`
- `GOOGLE_CSE_CX = "..."`

## Run the app

```powershell
streamlit run main.py
```

Then:
- Pick your Province, then City/Municipality
- Set your age and gender
- Click “Get Clothing Recommendation”

You’ll get:
- A short weather description (easy words, not numbers)
- Clothing items with pictures
- Add‑ons you might bring and quick reminders
- A peek at the next few hours (simple language)

## Notes

- If an image can’t be fetched, a simple placeholder shows up.
- This is a student project, so it’s not perfect, but it’s easy to read and use.