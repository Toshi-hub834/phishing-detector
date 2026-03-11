#!/usr/bin/env python3
"""
Phishing Email Detector
Author: George Skhirtladze
Description: ML-powered phishing email classifier using Random Forest + TF-IDF.
             Analyzes emails and generates HTML analysis reports.
"""

import argparse
import sys
from modules.model import PhishingDetector
from modules.report import ReportGenerator


BANNER = """
 ____  _     _     _     _               ____       _            _
|  _ \| |__ (_)___| |__ (_)_ __   __ _  |  _ \  ___| |_ ___  ___| |_ ___  _ __
| |_) | '_ \| / __| '_ \| | '_ \ / _` | | | | |/ _ \ __/ _ \/ __| __/ _ \| '__|
|  __/| | | | \__ \ | | | | | | | (_| | | |_| |  __/ ||  __/ (__| || (_) | |
|_|   |_| |_|_|___/_| |_|_|_| |_|\__, | |____/ \___|\__\___|\___|\__\___/|_|
                                   |___/
  ML-Powered Phishing Email Classifier
  github.com/Toshi-hub834
"""


def parse_args():
    parser = argparse.ArgumentParser(description="Phishing Email Detector")
    subparsers = parser.add_subparsers(dest="command")

    
    analyze = subparsers.add_parser("analyze", help="Analyze an email")
    analyze.add_argument("--subject", required=True, help="Email subject line")
    analyze.add_argument("--body", required=True, help="Email body text")
    analyze.add_argument("--sender", default="", help="Sender email address")
    analyze.add_argument("--report", default="", help="Save HTML report to path")

    
    subparsers.add_parser("interactive", help="Analyze emails interactively")

    return parser.parse_args()


def analyze_email(detector, subject, body, sender, report_path=""):
    email = {"subject": subject, "body": body, "sender": sender}
    result = detector.predict(email)

    print("\n" + "=" * 60)
    print(f"  VERDICT      : {result['prediction']}")
    print(f"  RISK LEVEL   : {result['risk_level']}")
    print(f"  CONFIDENCE   : {result['confidence']}%")
    print(f"  PHISHING     : {result['phishing_probability']}%")
    print(f"  LEGITIMATE   : {result['legitimate_probability']}%")

    if result["heuristic_flags"]:
        print("\n  HEURISTIC FLAGS:")
        for k, v in result["heuristic_flags"].items():
            print(f"    - {k.replace('_', ' ').title()}: {v}")

    print("=" * 60)

    if report_path:
        reporter = ReportGenerator()
        reporter.generate(email, result, report_path)

    return result


def interactive_mode(detector):
    print("\n[*] Interactive mode — type 'quit' to exit\n")
    while True:
        print("-" * 40)
        subject = input("Subject : ").strip()
        if subject.lower() == "quit":
            break
        sender = input("Sender  : ").strip()
        body = input("Body    : ").strip()

        if not subject and not body:
            print("[!] Please enter at least a subject or body.")
            continue

        analyze_email(detector, subject, body, sender)


def main():
    args = parse_args()
    print(BANNER)

    detector = PhishingDetector()
    try:
        detector.load()
    except FileNotFoundError:
        print("[!] No trained model found. Please run train.py first:")
        print("    python3 train.py")
        sys.exit(1)

    if args.command == "analyze":
        analyze_email(
            detector,
            subject=args.subject,
            body=args.body,
            sender=args.sender,
            report_path=args.report
        )
    elif args.command == "interactive":
        interactive_mode(detector)
    else:
        print("[*] Usage:")
        print("    python3 detector.py analyze --subject '...' --body '...' --sender '...'")
        print("    python3 detector.py interactive")
        print("\n[*] Train the model first:")
        print("    python3 train.py")


if __name__ == "__main__":
    main()