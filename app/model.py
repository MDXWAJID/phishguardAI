import joblib

from .config import MODEL_PATH
from .features import extract_features

_model = None


def load_model():
    global _model
    _model = joblib.load(MODEL_PATH)
    return _model


def get_model():
    if _model is None:
        return load_model()
    return _model


def predict(content: str, content_type: str = "auto"):
    features, values, resolved_type = extract_features(content, content_type)
    clf = get_model()

    proba = clf.predict_proba([values])[0]
    classes = list(clf.classes_)

    if 1 in classes:
        phishing_prob = float(proba[classes.index(1)])
    else:
        phishing_prob = 0.0

    safe_prob = 1.0 - phishing_prob
    verdict = "phishing" if phishing_prob >= 0.5 else "safe"
    confidence = round(max(phishing_prob, safe_prob) * 100, 1)

    return verdict, confidence, features, resolved_type