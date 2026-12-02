"""Idempotent seed data for digital safety lessons, quizzes, default school, and model version."""

from __future__ import annotations

import json
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.governance import LearningModule, QuizQuestion
from app.models.safety import ModelVersion
from app.models.user import School

MODULES_DATA = [
    {
        "slug": "understanding-cyberbullying",
        "title": "Understanding Cyberbullying",
        "topic": "cyberbullying",
        "age_group": "all",
        "summary": "Learn what cyberbullying looks like, why it is never your fault, and calm steps to take.",
        "content_markdown": (
            "Cyberbullying happens when someone uses messages, games, or social apps to insult, "
            "threaten, leave out, or embarrass another person repeatedly.\n\n"
            "**Remember:** You are never responsible for someone else's hurtful words. Saving a "
            "screenshot safely and telling a parent, teacher, or school counselor helps stop it."
        ),
        "questions": [
            (
                "If someone sends repeated hurtful messages in a game chat, what is the safest first step?",
                [
                    "Send mean insults back so they stop",
                    "Save evidence if safe, block/report them, and tell a trusted adult",
                    "Delete your account immediately without telling anyone",
                ],
                1,
                "Saving evidence calmly, blocking/reporting, and involving a trusted adult keeps you safe without escalating conflict.",
            ),
            (
                "Whose fault is cyberbullying?",
                [
                    "The person who chose to bully",
                    "The person who received the message",
                    "Both people equally",
                ],
                0,
                "Hurtful behavior is always the choice of the sender, never the fault of the target.",
            ),
        ],
    },
    {
        "slug": "identifying-online-scams",
        "title": "Identifying Online Scams & Too-Good-To-Be-True Offers",
        "topic": "scams",
        "age_group": "all",
        "summary": "Spot fake giveaways, free game currency tricks, and urgent prize traps.",
        "content_markdown": (
            "Scammers often promise free game coins, gift cards, or rare items if you act fast, "
            "type your password, or share an OTP code.\n\n"
            "**Rule of thumb:** Real platforms never ask for your password or OTP to give a prize."
        ),
        "questions": [
            (
                "A stranger offers 10,000 free game coins if you share your login password. What should you do?",
                [
                    "Share the password quickly before the offer expires",
                    "Ignore it, never share your password, and tell a guardian",
                    "Use your parent's email instead",
                ],
                1,
                "Legitimate games never need your password to grant rewards.",
            ),
        ],
    },
    {
        "slug": "recognizing-suspicious-links",
        "title": "Recognizing Suspicious Links",
        "topic": "phishing_links",
        "age_group": "all",
        "summary": "Spot misspelled brand names, weird endings, and deceptive subdomains before clicking.",
        "content_markdown": (
            "Phishing links try to imitate trusted websites—for example `r0blox-login.xyz` instead of "
            "`roblox.com`. Even a padlock icon (HTTPS) only encrypts the connection; scammers can get HTTPS too!\n\n"
            "Use KidShield's Link Checker whenever a URL looks unfamiliar."
        ),
        "questions": [
            (
                "Does a padlock icon (HTTPS) guarantee a website is safe and honest?",
                [
                    "Yes, HTTPS means the site is verified safe",
                    "No, scammers can also use HTTPS on fake websites",
                    "Only on mobile phones",
                ],
                1,
                "HTTPS protects data in transit, but fake phishing domains can still enable HTTPS.",
            ),
        ],
    },
    {
        "slug": "protecting-passwords",
        "title": "Protecting Passwords & OTP Codes",
        "topic": "passwords",
        "age_group": "all",
        "summary": "Build strong passwords and keep one-time passcodes completely private.",
        "content_markdown": (
            "Use long, unique passphrases made of unrelated words and numbers. Never share your "
            "password or SMS/app OTP code—even with friends or people claiming to be moderators."
        ),
        "questions": [
            (
                "Who is allowed to ask for your 6-digit OTP verification code?",
                [
                    "Online friends helping you level up",
                    "Customer support in a game chat",
                    "Nobody—keep OTP codes completely private",
                ],
                2,
                "OTP codes protect your accounts; sharing them lets others take over.",
            ),
        ],
    },
    {
        "slug": "personal-information-safety",
        "title": "Keeping Personal Information Safe",
        "topic": "privacy",
        "age_group": "all",
        "summary": "Know what details stay private: home address, school name, phone number, and photos.",
        "content_markdown": (
            "Personal information includes your full name, school, uniform photos, home address, "
            "phone number, and daily schedule. Keep these off public chats and profiles."
        ),
        "questions": [
            (
                "Which detail is unsafe to share in a public gaming lobby?",
                [
                    "Your favorite color",
                    "Your home address and the time you walk home",
                    "Your favorite puzzle game",
                ],
                1,
                "Location, schedule, and address details should stay strictly private.",
            ),
        ],
    },
    {
        "slug": "safe-online-communication",
        "title": "Safe & Kind Online Communication",
        "topic": "communication",
        "age_group": "all",
        "summary": "Communicate respectfully and recognize manipulation or secrecy pressure.",
        "content_markdown": (
            "Healthy friendships never require hiding chats from your parents or moving to secret apps. "
            "If someone pressures you to keep a secret or sends guilt-tripping messages, step back and tell an adult."
        ),
        "questions": [
            (
                "Someone online says 'Real friends keep our chat secret from your parents.' What is that?",
                [
                    "A normal friendship rule",
                    "A manipulation warning sign to show a trusted adult right away",
                    "A fun secret club",
                ],
                1,
                "Pressuring minors to hide conversations from parents or teachers is a serious warning sign.",
            ),
        ],
    },
    {
        "slug": "reporting-uncomfortable-situations",
        "title": "Reporting Uncomfortable Situations",
        "topic": "reporting",
        "age_group": "all",
        "summary": "How to use KidShield and platform reporting tools safely.",
        "content_markdown": (
            "You do not need to wait until something gets huge to ask for help. If a message makes "
            "you feel uneasy, use KidShield's Report page to record what happened and receive a tracking number."
        ),
        "questions": [
            (
                "When should you report an online interaction?",
                [
                    "Only after months of bullying",
                    "Whenever an interaction feels threatening, manipulative, or uncomfortable",
                    "Never, unless you know the person in real life",
                ],
                1,
                "Early reporting helps trusted adults support you sooner.",
            ),
        ],
    },
    {
        "slug": "trusted-adults-guide",
        "title": "Knowing When to Contact a Trusted Adult",
        "topic": "trusted_adults",
        "age_group": "all",
        "summary": "Identify trusted adults in your family and school and know what to share.",
        "content_markdown": (
            "Trusted adults include parents, guardians, aunts/uncles, teachers, and school counselors. "
            "If anyone threatens your safety, asks for photos, or pressures you to meet, tell a trusted adult immediately."
        ),
        "questions": [
            (
                "If a message threatens your safety at school tomorrow, what should you do?",
                [
                    "Keep it quiet so nobody gets mad",
                    "Tell a parent, guardian, or teacher immediately",
                    "Arrange to meet them alone to talk it out",
                ],
                1,
                "Threats of harm must always be shared immediately with a parent, guardian, or school adult.",
            ),
        ],
    },
    {
        "slug": "upi-payment-fraud-defense",
        "title": "UPI, QR Code & Payment Fraud Defense",
        "topic": "upi_payment",
        "age_group": "18_25",
        "summary": "Understand why entering a UPI PIN or scanning a QR code always sends money out—never receives it.",
        "content_markdown": (
            "Scammers often pose as marketplace buyers, customer support, or cashback senders and ask you "
            "to scan a QR code or enter your UPI PIN to 'receive' money.\n\n"
            "**Golden Rule:** Receiving money via UPI NEVER requires entering your UPI PIN or approving a collect request."
        ),
        "questions": [
            (
                "A buyer on a classifieds site sends a QR code and asks you to enter your UPI PIN to receive payment. What happens if you do?",
                [
                    "Money is credited into your bank account",
                    "Money is debited OUT of your bank account to the scammer",
                    "It verifies your identity safely",
                ],
                1,
                "Entering a UPI PIN only authorizes outgoing payments—never incoming receipts.",
            ),
        ],
    },
    {
        "slug": "fake-job-internship-scams",
        "title": "Spotting Fake Job & Internship Offers",
        "topic": "fake_jobs",
        "age_group": "18_25",
        "summary": "Recognize upfront registration fees, WhatsApp HR tricks, and paid 'task' scams.",
        "content_markdown": (
            "Fake recruiters target students and job seekers with instant offers promising high remote pay, "
            "followed by demands for registration fees, laptop security deposits, or starter-kit payments.\n\n"
            "**Verify first:** Check the company's official careers domain and never pay to get hired."
        ),
        "questions": [
            (
                "An HR message on WhatsApp offers a remote internship if you pay a Rs 1,500 refundable laptop deposit. What is it?",
                [
                    "Standard company onboarding",
                    "A fake job/internship fee scam",
                    "A government tax",
                ],
                1,
                "Legitimate employers and internship programs never ask candidates for upfront deposits or fees.",
            ),
        ],
    },
    {
        "slug": "otp-remote-access-security",
        "title": "OTP, 2FA & Remote-Access Security",
        "topic": "otp_security",
        "age_group": "26_59",
        "summary": "Protect accounts from OTP phishing, MFA fatigue, and AnyDesk/TeamViewer support traps.",
        "content_markdown": (
            "Attackers posing as bank, telecom, or IT helpdesk agents ask victims to read SMS OTPs aloud "
            "or install remote-access tools like AnyDesk, TeamViewer, or QuickSupport.\n\n"
            "**Remember:** Legitimate support teams never need your OTP or remote control of your phone."
        ),
        "questions": [
            (
                "Someone claiming to be from bank support asks you to install AnyDesk to fix a failed refund. What should you do?",
                [
                    "Install it and share the 9-digit screen code",
                    "Hang up immediately—remote-access apps let scammers control your device and banking apps",
                    "Read them your ATM PIN instead",
                ],
                1,
                "Never install screen-sharing or remote-access apps at the request of an unsolicited caller.",
            ),
        ],
    },
    {
        "slug": "identity-theft-digital-arrest",
        "title": "Identity Theft & 'Digital Arrest' Impersonation",
        "topic": "impersonation",
        "age_group": "60_plus",
        "summary": "Defend against fake police, RBI, customs, and executive impersonation calls.",
        "content_markdown": (
            "Fraudsters impersonate Cyber Crime Police, CBI, RBI, or company executives to frighten victims "
            "into staying on video calls ('digital arrest') and transferring money to 'safe accounts'.\n\n"
            "**Fact:** Indian police and regulators NEVER arrest anyone over video calls or demand bail/fines via UPI."
        ),
        "questions": [
            (
                "A video caller in a police uniform says your Aadhaar is linked to a parcel and you are under 'digital arrest' unless you transfer bail. What is true?",
                [
                    "You must transfer money right away to clear your name",
                    "It is an impersonation scam—law enforcement never conducts digital arrests or collects fines on video calls",
                    "You should share your PAN and bank balance",
                ],
                1,
                "Always hang up, refuse to transfer money, and verify with family or your local police station.",
            ),
        ],
    },
    {
        "slug": "social-engineering-workplace",
        "title": "Social Engineering & Workplace Phishing",
        "topic": "social_engineering",
        "age_group": "26_59",
        "summary": "Spot artificial urgency, CEO/vendor impersonation, and MFA approval fatigue.",
        "content_markdown": (
            "Social engineers manufacture fake urgency ('handle this wire transfer in 15 minutes and do not tell finance') "
            "or trigger repeated MFA push prompts hoping you tap Approve.\n\n"
            "**Defense:** Verify financial or credential requests out-of-band using a known phone number or internal ticket."
        ),
        "questions": [
            (
                "You receive an email from a personal Gmail claiming to be your CEO asking you to buy gift cards secretly right now. What should you do?",
                [
                    "Buy the gift cards quickly to help",
                    "Verify through your company's official internal directory/phone before taking any action",
                    "Reply with your corporate password",
                ],
                1,
                "Secretive, urgent payment or gift-card requests from outside addresses are classic executive impersonation.",
            ),
        ],
    },
    {
        "slug": "senior-citizen-scam-shield",
        "title": "Senior Citizen Calm Scam Shield",
        "topic": "senior_safety",
        "age_group": "60_plus",
        "summary": "Simple, calm steps to protect pensions, KYC updates, electricity bills, and family contacts.",
        "content_markdown": (
            "Scammers target seniors with urgent messages about pension suspension, expired bank KYC, "
            "or a relative in sudden trouble.\n\n"
            "**Take your time:** Hang up, never let anyone rush you, and call your family member or bank branch directly."
        ),
        "questions": [
            (
                "An SMS warns your electricity or pension will be cut off tonight unless you click a short link and pay Rs 10 KYC fee. What should you do?",
                [
                    "Click the link quickly so service is not stopped",
                    "Do not click—check your official utility app or call a family member to verify",
                    "Send your Aadhaar and debit card CVV on WhatsApp",
                ],
                1,
                "Urgent disconnection or KYC-fee SMS links are common phishing traps.",
            ),
        ],
    },
]


def seed_initial_data(db: Session) -> None:
    """Populate learning modules, default demo school, and active ML version idempotently."""
    settings = get_settings()

    if not db.scalar(select(School).where(School.code == "GREENVALLEY01")):
        db.add(
            School(
                name="Green Valley Public School",
                code="GREENVALLEY01",
                district="Central District",
                is_active=True,
            )
        )

    # Seed ModelVersion from evaluation report if present
    report_path = Path(settings.ML_MODEL_DIR) / "evaluation_report.json"
    metrics = {}
    model_name = settings.ACTIVE_MODEL_NAME
    model_type = "tfidf_logreg"
    if report_path.exists():
        data = json.loads(report_path.read_text(encoding="utf-8"))
        model_name = data.get("active_model_name", model_name)
        model_type = data.get("active_model_type", model_type)
        metrics = data.get("active_metrics", {})

    existing_model = db.scalar(select(ModelVersion).where(ModelVersion.version_tag == model_name))
    if not existing_model:
        db.add(
            ModelVersion(
                model_name="KidShield Universal Safety Classifier",
                version_tag=model_name,
                model_type=model_type,
                metrics_json=metrics,
                is_active=True,
            )
        )
    elif metrics:
        existing_model.metrics_json = metrics

    existing_slugs = set(db.scalars(select(LearningModule.slug)).all())
    for idx, mod in enumerate(MODULES_DATA):
        if mod["slug"] in existing_slugs:
            continue
        lm = LearningModule(
            slug=mod["slug"],
            title=mod["title"],
            topic=mod["topic"],
            age_group=mod["age_group"],
            summary=mod["summary"],
            content_markdown=mod["content_markdown"],
            order_index=idx + 1,
            is_published=True,
        )
        db.add(lm)
        db.flush()
        for q_idx, (q_text, opts, correct_idx, exp_text) in enumerate(mod["questions"]):
            db.add(
                QuizQuestion(
                    module_id=lm.id,
                    question_text=q_text,
                    options_json=opts,
                    correct_option_index=correct_idx,
                    explanation_text=exp_text,
                    order_index=q_idx + 1,
                )
            )
    db.commit()


if __name__ == "__main__":
    from app.database.session import SessionLocal

    with SessionLocal() as session:
        seed_initial_data(session)
        print("KidShield seed data verified.")
