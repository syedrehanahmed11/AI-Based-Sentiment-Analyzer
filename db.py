from datetime import datetime, timezone
from pymongo import MongoClient, DESCENDING
import config

_client = MongoClient(config.MONGO_URI, serverSelectionTimeoutMS=3000)
_col = _client[config.MONGO_DB]["analyses"]
_col.create_index([("created_at", DESCENDING)])
_col.create_index("label")


def save_many(docs):
    now = datetime.now(timezone.utc)
    for d in docs:
        d["created_at"] = now
    if docs:
        _col.insert_many(docs)
    for d in docs:
        d.pop("_id", None)
    return docs


def recent(limit=50):
    cur = _col.find({}, {"_id": 0}).sort("created_at", DESCENDING).limit(limit)
    out = []
    for d in cur:
        d["created_at"] = d["created_at"].isoformat()
        out.append(d)
    return out


def stats(days=14):
    counts = {"positive": 0, "neutral": 0, "negative": 0}
    for r in _col.aggregate([{"$group": {"_id": "$label", "n": {"$sum": 1}}}]):
        counts[r["_id"]] = r["n"]

    trend = {}
    pipeline = [
        {"$group": {
            "_id": {
                "day": {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
                "label": "$label",
            },
            "n": {"$sum": 1},
        }},
        {"$sort": {"_id.day": 1}},
    ]
    for r in _col.aggregate(pipeline):
        day = r["_id"]["day"]
        trend.setdefault(day, {"positive": 0, "neutral": 0, "negative": 0})
        trend[day][r["_id"]["label"]] = r["n"]
    days_sorted = sorted(trend)[-days:]
    avg = list(_col.aggregate([{"$group": {"_id": None, "avg": {"$avg": "$score"}}}]))
    return {
        "counts": counts,
        "total": sum(counts.values()),
        "avg_confidence": round(avg[0]["avg"], 3) if avg else 0,
        "trend": {"days": days_sorted, "series": [trend[d] for d in days_sorted]},
    }


def clear():
    _col.delete_many({})
