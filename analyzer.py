"""Hugging Face sentiment pipeline wrapper (lazy-loaded singleton)."""
from functools import lru_cache
from transformers import pipeline
import config

LABELS = ("positive", "neutral", "negative")


@lru_cache(maxsize=1)
def _pipe():
    return pipeline(
        "text-classification",
        model=config.MODEL_NAME,
        top_k=None,          # return scores for all classes
        truncation=True,
        max_length=512,
    )


def _normalize(label: str) -> str:
    l = label.lower()
    if "pos" in l or l == "label_2":
        return "positive"
    if "neg" in l or l == "label_0":
        return "negative"
    return "neutral"


def analyze(texts):
    """Return a list of {label, score, scores} for each input text."""
    if isinstance(texts, str):
        texts = [texts]
    outputs = _pipe()(list(texts))
    results = []
    for out in outputs:
        scores = {l: 0.0 for l in LABELS}
        for item in out:
            scores[_normalize(item["label"])] = round(float(item["score"]), 4)
        label = max(scores, key=scores.get)
        results.append({"label": label, "score": scores[label], "scores": scores})
    return results
