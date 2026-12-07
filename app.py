import csv
import io
from flask import Flask, jsonify, render_template, request, Response

import analyzer
import db

app = Flask(__name__)
MAX_BATCH = 500


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/analyze")
def api_analyze():
    """Body: {"text": "..."} or {"texts": ["...", "..."], "source": "twitter"}"""
    data = request.get_json(silent=True) or {}
    texts = data.get("texts") or ([data["text"]] if data.get("text") else [])
    texts = [t.strip() for t in texts if isinstance(t, str) and t.strip()]
    if not texts:
        return jsonify(error="Provide 'text' or 'texts'."), 400
    if len(texts) > MAX_BATCH:
        return jsonify(error=f"Max {MAX_BATCH} texts per request."), 400

    source = data.get("source", "manual")
    results = analyzer.analyze(texts)
    docs = [{"text": t, "source": source, **r} for t, r in zip(texts, results)]
    return jsonify(results=db.save_many(docs))


@app.post("/api/upload")
def api_upload():
    """CSV upload; uses a 'text' or 'review' column (or the first column)."""
    f = request.files.get("file")
    if not f:
        return jsonify(error="No file uploaded."), 400
    reader = csv.DictReader(io.StringIO(f.read().decode("utf-8-sig")))
    col = next((c for c in (reader.fieldnames or [])
                if c.lower() in ("text", "review", "comment", "tweet")),
               (reader.fieldnames or [None])[0])
    texts = [r[col].strip() for r in reader if r.get(col) and r[col].strip()][:MAX_BATCH]
    if not texts:
        return jsonify(error="No text rows found."), 400
    results = analyzer.analyze(texts)
    docs = [{"text": t, "source": f.filename, **r} for t, r in zip(texts, results)]
    saved = db.save_many(docs)
    return jsonify(count=len(saved))


@app.get("/api/stats")
def api_stats():
    return jsonify(db.stats())


@app.get("/api/history")
def api_history():
    return jsonify(db.recent(int(request.args.get("limit", 50))))


@app.get("/api/export.csv")
def api_export():
    rows = db.recent(10000)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["created_at", "source", "label", "score", "text"])
    for r in rows:
        w.writerow([r["created_at"], r["source"], r["label"], r["score"], r["text"]])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=sentiment_report.csv"})


@app.post("/api/clear")
def api_clear():
    db.clear()
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
