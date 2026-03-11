

import pickle
import os
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.model_selection import train_test_split
from scipy.sparse import hstack, csr_matrix

from modules.preprocessor import EmailPreprocessor
from modules.features import FeatureExtractor

MODEL_PATH = "model/phishing_model.pkl"
VECTORIZER_PATH = "model/vectorizer.pkl"


class PhishingDetector:
    def __init__(self):
        self.preprocessor = EmailPreprocessor()
        self.feature_extractor = FeatureExtractor()
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            stop_words='english',
            min_df=2
        )
        self.classifier = RandomForestClassifier(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1
        )
        self.is_trained = False

    def _build_features(self, emails: list, fit_vectorizer: bool = False) -> np.ndarray:
        """Combine TF-IDF and heuristic features."""
        texts = []
        heuristic_features = []

        for email in emails:
            subject = email.get("subject", "")
            body = email.get("body", "")
            sender = email.get("sender", "")

            cleaned = self.preprocessor.clean(f"{subject} {body}")
            texts.append(cleaned)

            feats = self.feature_extractor.extract(subject, body, sender)
            heuristic_features.append(list(feats.values()))

        if fit_vectorizer:
            tfidf_matrix = self.vectorizer.fit_transform(texts)
        else:
            tfidf_matrix = self.vectorizer.transform(texts)

        heuristic_matrix = csr_matrix(np.array(heuristic_features))
        combined = hstack([tfidf_matrix, heuristic_matrix])
        return combined

    def train(self, emails: list, labels: list) -> dict:
        """Train the model and return evaluation metrics."""
        print("[*] Building feature matrix...")
        X = self._build_features(emails, fit_vectorizer=True)
        y = np.array(labels)

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        print(f"[*] Training on {X_train.shape[0]} samples...")
        self.classifier.fit(X_train, y_train)
        self.is_trained = True

        y_pred = self.classifier.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        print(f"[+] Accuracy: {accuracy:.4f}")
        print("\n" + classification_report(y_test, y_pred, target_names=["Legitimate", "Phishing"]))

        return {
            "accuracy": accuracy,
            "report": classification_report(y_test, y_pred, target_names=["Legitimate", "Phishing"]),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
            "train_size": X_train.shape[0],
            "test_size": X_test.shape[0],
        }

    def predict(self, email: dict) -> dict:
        """Predict whether a single email is phishing."""
        if not self.is_trained:
            raise RuntimeError("Model not trained. Run train.py first.")

        features = self._build_features([email], fit_vectorizer=False)
        prediction = self.classifier.predict(features)[0]
        probabilities = self.classifier.predict_proba(features)[0]
        confidence = float(max(probabilities))

        heuristic_feats = self.feature_extractor.extract(
            email.get("subject", ""),
            email.get("body", ""),
            email.get("sender", "")
        )

        return {
            "prediction": "PHISHING" if prediction == 1 else "LEGITIMATE",
            "confidence": round(confidence * 100, 2),
            "phishing_probability": round(float(probabilities[1]) * 100, 2),
            "legitimate_probability": round(float(probabilities[0]) * 100, 2),
            "risk_level": self._risk_level(float(probabilities[1])),
            "heuristic_flags": {k: v for k, v in heuristic_feats.items() if v and v != 0},
        }

    def _risk_level(self, phishing_prob: float) -> str:
        if phishing_prob >= 0.85:
            return "CRITICAL"
        elif phishing_prob >= 0.65:
            return "HIGH"
        elif phishing_prob >= 0.40:
            return "MEDIUM"
        else:
            return "LOW"

    def save(self):
        """Save trained model and vectorizer to disk."""
        os.makedirs("model", exist_ok=True)
        with open(MODEL_PATH, "wb") as f:
            pickle.dump(self.classifier, f)
        with open(VECTORIZER_PATH, "wb") as f:
            pickle.dump(self.vectorizer, f)
        print(f"[+] Model saved to {MODEL_PATH}")

    def load(self):
        """Load trained model and vectorizer from disk."""
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError("No trained model found. Run train.py first.")
        with open(MODEL_PATH, "rb") as f:
            self.classifier = pickle.load(f)
        with open(VECTORIZER_PATH, "rb") as f:
            self.vectorizer = pickle.load(f)
        self.is_trained = True
        print("[+] Model loaded successfully")