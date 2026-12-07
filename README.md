# AI-Based Sentiment Analyzer

Classifies social media posts / product reviews as **positive, neutral or negative** using a Hugging Face
Transformers model, stores results in **MongoDB**, and shows them in a **Flask** dashboard with charts.

## Setup
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                               # edit if your MongoDB isn't on localhost
# start MongoDB (e.g. `docker run -d -p 27017:27017 mongo`)
python app.py                                      # http://localhost:5000
```
First run downloads the model (~500 MB). Try uploading `sample_reviews.csv`.

## API
| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/analyze` | `{"text": "..."}` or `{"texts": [...], "source": "twitter"}` |
| POST | `/api/upload` | multipart CSV (`text`/`review` column) |
| GET | `/api/stats` | counts, avg confidence, daily trend |
| GET | `/api/history` | latest results |
| GET | `/api/export.csv` | full report export |

## Structure
`app.py` routes · `analyzer.py` HF pipeline · `db.py` MongoDB layer · `templates/` + `static/` dashboard
