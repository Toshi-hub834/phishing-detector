"""
Feature Extraction Module
Extracts heuristic and statistical features from emails
to supplement TF-IDF text features.
"""

import re
from modules.preprocessor import EmailPreprocessor



PHISHING_KEYWORDS = [
    "verify your account", "confirm your identity", "click here",
    "urgent", "immediately", "your account has been", "suspended",
    "limited time", "act now", "winner", "congratulations",
    "you have been selected", "free gift", "claim your",
    "password expired", "update your payment", "unusual activity",
    "security alert", "log in to confirm", "dear customer",
    "dear user", "valued customer", "kindly", "do not ignore",
    "final notice", "last chance", "verify now", "account locked",
]

SUSPICIOUS_DOMAINS = [
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly",
    "is.gd", "buff.ly", "adf.ly", "tiny.cc"
]


class FeatureExtractor:
    def __init__(self):
        self.preprocessor = EmailPreprocessor()

    def extract(self, subject: str, body: str, sender: str = "") -> dict:
        """Extract all features from a single email."""
        combined = f"{subject} {body}".lower()
        urls = self.preprocessor.extract_urls(body)
        ips = self.preprocessor.extract_ips(body)

        features = {
            
            "keyword_count":         self._count_keywords(combined),
            "has_urgent_subject":    int(self._is_urgent_subject(subject)),

            
            "url_count":             len(urls),
            "has_ip_url":            int(len(ips) > 0),
            "has_shortened_url":     int(self._has_shortened_url(urls)),
            "url_domain_mismatch":   int(self._url_domain_mismatch(sender, urls)),

            
            "exclamation_count":     body.count("!"),
            "caps_ratio":            self._caps_ratio(body),
            "html_tag_count":        len(re.findall(r'<[^>]+>', body)),
            "has_form":              int("<form" in body.lower()),
            "has_password_field":    int('type="password"' in body.lower()),

            
            "sender_has_numbers":    int(bool(re.search(r'\d{3,}', sender))),
            "sender_domain_length":  self._sender_domain_length(sender),

            
            "subject_length":        len(subject),
            "body_length":           len(body),
            "body_word_count":       len(body.split()),
        }

        return features

    def _count_keywords(self, text: str) -> int:
        return sum(1 for kw in PHISHING_KEYWORDS if kw in text)

    def _is_urgent_subject(self, subject: str) -> bool:
        urgent_words = ["urgent", "action required", "immediately", "alert",
                        "warning", "suspended", "verify", "confirm", "locked"]
        s = subject.lower()
        return any(w in s for w in urgent_words)

    def _has_shortened_url(self, urls: list) -> bool:
        return any(any(d in url for d in SUSPICIOUS_DOMAINS) for url in urls)

    def _url_domain_mismatch(self, sender: str, urls: list) -> bool:
        if not sender or not urls:
            return False
        try:
            sender_domain = sender.split("@")[-1].lower().strip(">")
            for url in urls:
                match = re.search(r'https?://([^/]+)', url)
                if match:
                    url_domain = match.group(1).lower()
                    if sender_domain not in url_domain and url_domain not in sender_domain:
                        return True
        except Exception:
            pass
        return False

    def _caps_ratio(self, text: str) -> float:
        if not text:
            return 0.0
        alpha = [c for c in text if c.isalpha()]
        if not alpha:
            return 0.0
        return sum(1 for c in alpha if c.isupper()) / len(alpha)

    def _sender_domain_length(self, sender: str) -> int:
        try:
            domain = sender.split("@")[-1].strip(">")
            return len(domain)
        except Exception:
            return 0