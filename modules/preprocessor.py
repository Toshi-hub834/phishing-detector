"""
Email Preprocessor Module
Cleans and normalizes raw email text for feature extraction.
"""

import re
import string


class EmailPreprocessor:
    def __init__(self):
        self.url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        self.ip_pattern = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')

    def extract_urls(self, text: str) -> list:
        """Extract all URLs from text."""
        return self.url_pattern.findall(text)

    def extract_ips(self, text: str) -> list:
        """Extract IP addresses from text."""
        return self.ip_pattern.findall(text)

    def extract_emails(self, text: str) -> list:
        """Extract email addresses from text."""
        return self.email_pattern.findall(text)

    def clean(self, text: str) -> str:
        """Clean and normalize email text."""
        if not text:
            return ""

        
        text = text.lower()

        
        text = self.url_pattern.sub(" URL_TOKEN ", text)

        
        text = self.ip_pattern.sub(" IP_TOKEN ", text)

        
        text = self.email_pattern.sub(" EMAIL_TOKEN ", text)

        
        text = re.sub(r'<[^>]+>', ' ', text)

        
        text = text.translate(str.maketrans(string.punctuation, ' ' * len(string.punctuation)))

        
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    def preprocess_batch(self, texts: list) -> list:
        """Clean a batch of email texts."""
        return [self.clean(t) for t in texts]