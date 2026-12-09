"""
AI Chatbot: intent classification with scikit-learn.

Pipeline: text -> TF-IDF features -> Logistic Regression -> intent.
If the model's confidence is below THRESHOLD, the bot says it did not
understand instead of guessing (this is the error-handling flow).

Run the chat:   python chatbot.py
"""
import json
import random
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

THRESHOLD = 0.30          # below this confidence -> "unknown"
FALLBACK = "Sorry, I did not understand that. Could you rephrase?"
DATA = Path(__file__).with_name("intents.json")


def load_intents(path=DATA):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def train(intents):
    texts, labels = [], []
    for name, block in intents.items():
        for pattern in block["patterns"]:
            texts.append(pattern.lower())
            labels.append(name)
    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), lowercase=True),
        LogisticRegression(C=20, max_iter=1000),
    )
    model.fit(texts, labels)
    return model


_intents = load_intents()
_model = train(_intents)


def predict_intent(text):
    """Return the intent name, or 'unknown' if the model is not confident."""
    if not text or not text.strip():
        return "unknown"
    probs = _model.predict_proba([text.lower()])[0]
    best = probs.argmax()
    if probs[best] < THRESHOLD:
        return "unknown"
    return _model.classes_[best]


def respond(text):
    intent = predict_intent(text)
    if intent == "unknown":
        return FALLBACK
    return random.choice(_intents[intent]["responses"])


if __name__ == "__main__":
    print("Chatbot ready. Type 'quit' to exit.")
    while True:
        message = input("You: ")
        if message.strip().lower() in {"quit", "exit"}:
            break
        print("Bot:", respond(message))
