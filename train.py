
"""
Training Script
Trains the phishing detection model on the dataset.
Run this once before using detector.py.
"""

import csv
import os
import random
from modules.model import PhishingDetector


PHISHING_EMAILS = [
    {"subject": "URGENT: Your account has been suspended", "sender": "security@paypa1.com", "body": "Dear Customer, Your account has been temporarily suspended due to unusual activity. Click here immediately to verify your identity: http://bit.ly/verify-now or your account will be permanently deleted within 24 hours. Act now!"},
    {"subject": "You have won $1,000,000!", "sender": "winner@lottery-intl.net", "body": "Congratulations! You have been selected as our lucky winner. Claim your prize now by clicking http://tinyurl.com/claim-prize. Limited time offer. Provide your bank details to receive your winnings."},
    {"subject": "Password expired - Action Required", "sender": "it-support@c0mpany.org", "body": "Dear User, Your password has expired. You must update it immediately to avoid losing access. Click here: http://192.168.1.100/reset-password. Do not ignore this message."},
    {"subject": "Security Alert: Unusual login detected", "sender": "noreply@app1e-support.com", "body": "We detected a login from an unknown device. If this wasn't you, verify your account NOW at http://bit.ly/apple-verify. Failure to verify will result in account suspension."},
    {"subject": "Final Notice: Update your payment information", "sender": "billing@netfl1x-update.com", "body": "Your Netflix subscription will be cancelled unless you update your payment method. Click here to update: http://goo.gl/payment-update. Last chance!"},
    {"subject": "Your package could not be delivered", "sender": "tracking@fedex-delivery.xyz", "body": "Dear Customer, We attempted to deliver your package but failed. Please confirm your address and pay a small redelivery fee at: http://adf.ly/redelivery. Act within 48 hours."},
    {"subject": "Verify your email address immediately", "sender": "admin@microsofft.com", "body": "Dear valued customer, please verify your Microsoft account email address by clicking: http://is.gd/ms-verify. Your account has been flagged for suspicious activity."},
    {"subject": "You have a pending bank transfer", "sender": "transfer@bank-of-america-secure.net", "body": "A transfer of $5,432 is pending in your account. Login to confirm: http://tiny.cc/boa-confirm. Enter your username, password and SSN to complete verification."},
    {"subject": "ACTION REQUIRED: Tax refund available", "sender": "irs-refunds@gov-irs.net", "body": "You are eligible for a tax refund of $892.00. Claim your refund immediately at http://bit.ly/irs-refund. Provide your social security number and bank routing number."},
    {"subject": "Your Amazon order has been cancelled", "sender": "orders@amaz0n-notify.com", "body": "Dear customer, your recent order has been cancelled due to payment issues. Reactivate at: http://goo.gl/amazon-reactivate. Urgent action required within 12 hours!!!"},
]

LEGITIMATE_EMAILS = [
    {"subject": "Team standup notes - Monday", "sender": "john.smith@company.com", "body": "Hi team, here are the notes from today's standup. We discussed the Q3 roadmap, the API refactor, and the upcoming security audit. Please review and add any comments by EOD. Thanks, John"},
    {"subject": "Re: Project deadline update", "sender": "manager@workplace.com", "body": "Thanks for the update. The new deadline works for us. Please make sure the documentation is ready before the review meeting on Thursday. Let me know if you need any resources."},
    {"subject": "Invoice #2847 from Acme Corp", "sender": "billing@acmecorp.com", "body": "Please find attached invoice #2847 for services rendered in October. Payment is due within 30 days. If you have any questions about this invoice, please contact our billing department at billing@acmecorp.com."},
    {"subject": "Conference room booking confirmation", "sender": "calendar@office365.com", "body": "Your booking for Conference Room B on November 15th from 2:00 PM to 3:30 PM has been confirmed. Attendees: Sarah, Mike, David. The room has a projector and whiteboard available."},
    {"subject": "Weekly newsletter - Tech Industry Updates", "sender": "newsletter@techdigest.io", "body": "This week in tech: OpenAI releases new model updates, cybersecurity spending increases by 12%, remote work policies evolve across major companies. Read the full stories on our website."},
    {"subject": "Your GitHub pull request was merged", "sender": "noreply@github.com", "body": "Pull request #234 'Fix authentication bug in login module' was merged into main by @reviewer. This closes issue #198. You can view the changes at github.com/org/repo/pull/234."},
    {"subject": "Meeting rescheduled to Thursday", "sender": "colleague@company.com", "body": "Hi, just a heads up that the product review meeting has been moved from Wednesday to Thursday at 10am. Same room, same agenda. Let me know if that doesn't work for you."},
    {"subject": "Q3 sales report attached", "sender": "analytics@company.com", "body": "Please find the Q3 sales report attached. Revenue was up 8% compared to Q2. Key highlights include strong performance in the enterprise segment and growth in EMEA markets. Full analysis in the document."},
    {"subject": "Subscription renewal confirmation", "sender": "support@spotify.com", "body": "Your Spotify Premium subscription has been renewed for another month. Your next billing date is December 1st. You can manage your subscription at spotify.com/account. Thank you for being a subscriber."},
    {"subject": "Code review requested", "sender": "dev@company.com", "body": "Hi, could you review the changes I made to the authentication module? I've addressed the security concerns raised in last week's audit. The PR is at github.com/company/repo/pull/45. Shouldn't take more than 20 minutes."},
]


def generate_dataset(n_phishing=500, n_legitimate=500):
    emails = []
    labels = []

    phishing_subjects = [
        "URGENT: Verify your account", "Your account is suspended",
        "Action required: Update payment", "Security alert - login detected",
        "Claim your prize now", "Password expired - reset immediately",
        "Final warning: Account deletion", "Suspicious activity detected",
        "You've been selected as winner", "Confirm your identity NOW"
    ]

    legitimate_subjects = [
        "Team meeting notes", "Project update", "Invoice attached",
        "Weekly digest", "Re: your question", "Booking confirmation",
        "Monthly report", "Code review request", "Schedule update",
        "FYI - quick update"
    ]

    for i in range(n_phishing):
        base = random.choice(PHISHING_EMAILS)
        emails.append({
            "subject": random.choice(phishing_subjects) if random.random() > 0.3 else base["subject"],
            "sender": base["sender"],
            "body": base["body"]
        })
        labels.append(1)

    for i in range(n_legitimate):
        base = random.choice(LEGITIMATE_EMAILS)
        emails.append({
            "subject": random.choice(legitimate_subjects) if random.random() > 0.3 else base["subject"],
            "sender": base["sender"],
            "body": base["body"]
        })
        labels.append(0)

    combined = list(zip(emails, labels))
    random.shuffle(combined)
    return [e for e, _ in combined], [l for _, l in combined]


def main():
    print("[*] Generating training dataset...")
    emails, labels = generate_dataset(n_phishing=500, n_legitimate=500)
    print(f"[*] Dataset: {len(emails)} emails ({labels.count(1)} phishing, {labels.count(0)} legitimate)")

    detector = PhishingDetector()
    metrics = detector.train(emails, labels)
    detector.save()

    print(f"\n[+] Training complete.")
    print(f"[+] Accuracy: {metrics['accuracy']:.4f}")


if __name__ == "__main__":
    main()