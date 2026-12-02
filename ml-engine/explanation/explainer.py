"""Age- and segment-appropriate explanation generator for universal digital safety."""

from __future__ import annotations

from dataclasses import dataclass

CATEGORY_LABELS: dict[str, str] = {
    "safe_benign": "No clear safety concern detected",
    "insults_name_calling": "Hurtful insults or name-calling",
    "harassment": "Repeated unwanted messaging or harassment",
    "threatening_language": "Potential bullying and threatening language",
    "repeated_targeted_abuse": "Ongoing targeted abuse",
    "discriminatory_hateful": "Discriminatory or hateful language",
    "emotional_intimidation": "Emotional pressure or intimidation",
    "manipulative_communication": "Manipulative or secrecy-pressuring communication",
    "unsafe_pii_request": "Unsafe request for personal or identity information",
    "online_scam": "Suspected online scam or advance-fee fraud",
    "fake_job_internship": "Suspected fake job or internship offer",
    "upi_payment_fraud": "Suspected UPI / QR / payment fraud",
    "otp_account_security": "OTP, PIN, or remote-access account takeover risk",
    "identity_theft_impersonation": "Suspected authority, bank, or identity impersonation",
    "social_engineering": "Urgency or social-engineering pretexting",
}

SUGGESTED_ACTIONS: dict[str, list[str]] = {
    "safe_benign": [
        "If the context still feels uncomfortable, trust your instincts and verify through an official channel or trusted person.",
        "Keep passwords, OTPs, UPI PINs, and identity documents private.",
    ],
    "default_harmful": [
        "Do not reply with insults, threats, or personal details.",
        "Save screenshots or message details safely if needed.",
        "Block or report the sender on the original platform.",
        "Speak with a trusted adult, family member, HR/IT team, or counselor.",
    ],
    "threatening_language": [
        "Do not respond with threats or agree to meet the sender.",
        "Save evidence immediately if it is safe.",
        "Block or report the sender on the original platform.",
        "Tell a trusted family member, teacher, or local authorities right away.",
    ],
    "unsafe_pii_request": [
        "Do not share your address, school, Aadhaar/PAN, phone number, passwords, or private photos.",
        "Verify requests independently through official websites or known contacts.",
    ],
    "manipulative_communication": [
        "Do not keep chats secret from parents, guardians, or trusted family members.",
        "Do not switch to hidden apps or private calls when pressured.",
        "Show the conversation to a trusted adult right away.",
    ],
    "online_scam": [
        "Do not pay any 'clearance', 'processing', 'tax', or 'verification' fee to claim a prize or parcel.",
        "Verify utility, courier, or KYC alerts only through the official app or website—never via SMS links.",
        "Report suspected cyber fraud at cybercrime.gov.in (India: 1930) or your local cyber helpline.",
    ],
    "fake_job_internship": [
        "Legitimate employers and internships never ask candidates to pay registration, laptop, kit, or verification fees.",
        "Verify the recruiter's domain email against the company's official careers portal.",
        "Never share bank login credentials, Aadhaar/PAN scans, or money over WhatsApp/Telegram interviews.",
    ],
    "upi_payment_fraud": [
        "Remember: entering your UPI PIN or scanning a QR code ONLY sends money out—it is never required to receive money.",
        "Decline unexpected collect requests immediately.",
        "If you already authorized a payment, call your bank and cyber helpline (India: 1930) immediately.",
    ],
    "otp_account_security": [
        "Never share an OTP, 2FA code, CVV, or netbanking password with anyone, including callers claiming to be bank or tech support.",
        "Uninstall or close AnyDesk, TeamViewer, or QuickSupport if an unknown caller asked you to install it.",
        "Change compromised passwords immediately and enable hardware/app-based 2FA.",
    ],
    "identity_theft_impersonation": [
        "Law enforcement (CBI, RBI, Cyber Crime Police) never conducts 'digital arrest' or demands bail/fines over video calls or UPI.",
        "If a boss, relative, or bank contacts you from a new number asking for urgent money or gift cards, call them on their saved number first.",
        "Never transfer money to a 'safe account' on someone else's instructions.",
    ],
    "social_engineering": [
        "Pause—artificial urgency ('act in 15 minutes', 'do not tell anyone') is the #1 sign of social engineering.",
        "Verify the request through a separate official channel (known phone number, IT helpdesk ticket, or official portal).",
        "Never approve unexpected MFA/login prompts on your phone.",
    ],
}

# Age/segment-specific tone prefixes & category explanations
TIER_MESSAGES: dict[str, dict[str, str]] = {
    "7_12": {
        "safe_benign": "These words look calm and friendly. Still, if anything online ever feels confusing or strange, show a parent, guardian, or teacher.",
        "insults_name_calling": "These words are unkind and meant to hurt feelings. Nobody deserves mean name-calling, and checking this was the right step.",
        "harassment": "Someone seems to be bothering you repeatedly. You deserve a safe space online—a parent or teacher can help make it stop.",
        "threatening_language": "These words sound scary or threatening. Your safety comes first—step away from the chat and tell a parent, guardian, or teacher right away.",
        "repeated_targeted_abuse": "Being picked on again and again is not okay. You are not alone—let a trusted adult help you.",
        "discriminatory_hateful": "These words treat people unfairly because of who they are, and that is hurtful and wrong. Please show a parent or teacher.",
        "emotional_intimidation": "This message tries to make you feel alone or afraid to speak up. Those claims are not true—trusted adults care about you.",
        "manipulative_communication": "When someone tells you to keep secrets from your parents or teachers, that is a warning sign. Safe adults never ask you to hide chats.",
        "unsafe_pii_request": "This asks for private details like your address, school, password, or photo. Never share private information online without checking with a parent.",
        "online_scam": "Promises of free prizes, game coins, or surprise rewards that ask for fees or clicks are usually tricks. Show a parent before clicking anything.",
        "fake_job_internship": "Offers promising easy money or prizes for clicking links or paying fees are unsafe tricks. Ask a parent or teacher before replying.",
        "upi_payment_fraud": "Payment apps and QR codes are for adults only—never touch or approve payment requests if someone asks you online.",
        "otp_account_security": "Secret codes (OTPs) and passwords act like house keys. Never share them or install screen-sharing apps for strangers.",
        "identity_theft_impersonation": "People online sometimes pretend to be police, teachers, or family friends. Always check with your parents in person first.",
        "social_engineering": "If a message rushes you with scary countdowns or tells you not to ask adults, stop right away and show a parent.",
    },
    "13_17": {
        "safe_benign": "No clear harmful pattern stood out. Automated tools cannot read full context, so trust your instincts if something feels off.",
        "insults_name_calling": "This message uses demeaning insults. Disengaging and using platform mute/block/report tools protects your space.",
        "harassment": "This looks like persistent harassment. Saving screenshots safely and involving a parent, teacher, or counselor helps stop escalation.",
        "threatening_language": "These words sound threatening. Save evidence safely and inform a parent, teacher, or school authority immediately.",
        "repeated_targeted_abuse": "Repeated targeted hostility over days is cyberbullying. Preserving timestamps and reporting it to a trusted adult helps.",
        "discriminatory_hateful": "This contains discriminatory or hateful language targeting identity. You never have to tolerate hate—document and report it.",
        "emotional_intimidation": "This message uses guilt or social isolation to pressure you into staying silent. You are not responsible for someone else's abuse.",
        "manipulative_communication": "Pressuring you to keep secrets from family or move to hidden apps is a major manipulation red flag. Loop in a trusted adult.",
        "unsafe_pii_request": "This asks for sensitive personal, location, or identity details. Keep addresses, photos, and IDs private.",
        "online_scam": "Giveaways, fake parcel/KYC notices, and 'double your money' pitches are classic online scams. Never pay fees or enter details.",
        "fake_job_internship": "Watch out for fake internship/part-time offers asking for registration fees, starter kits, or WhatsApp tasks—real internships never charge you.",
        "upi_payment_fraud": "Entering a UPI PIN or scanning a QR code always sends money out—never accept a collect request to 'receive' a prize or refund.",
        "otp_account_security": "Sharing an OTP, password, or AnyDesk/TeamViewer code lets attackers take over your accounts. Keep codes strictly private.",
        "identity_theft_impersonation": "Scammers impersonate police, brands, or friends with urgent money requests. Verify directly through an official channel.",
        "social_engineering": "Urgency ('act in 15 minutes') and secrecy ('don't tell anyone') are classic social-engineering pressure tactics. Pause and verify.",
    },
    "18_25": {
        "safe_benign": "No clear threat signals were detected. Automated analysis has limits—verify unexpected requests through official portals.",
        "insults_name_calling": "Targeted insults detected. Consider muting, blocking, and documenting if the behavior continues.",
        "harassment": "Patterns match persistent online harassment. Preserve evidence and use platform reporting or campus/workplace support.",
        "threatening_language": "Potential threat of harm detected. Preserve evidence safely and notify trusted contacts, campus security, or local authorities.",
        "repeated_targeted_abuse": "Ongoing targeted abuse detected. Keep chronological evidence and report to platform moderators or support teams.",
        "discriminatory_hateful": "Discriminatory or hateful language detected. Document if safe and report through platform or institutional channels.",
        "emotional_intimidation": "Coercive or shaming pressure detected. Disengage and reach out to trusted friends, family, or support services.",
        "manipulative_communication": "Secrecy, blackmail-style leverage, or isolation cues detected. Do not comply with demands; document and seek support.",
        "unsafe_pii_request": "Sensitive identity or personal data (Aadhaar/PAN/address/private photos) is being requested. Verify legitimacy before sharing.",
        "online_scam": "Strong signs of advance-fee, crypto, task, or parcel/KYC scam. Do not transfer money or click unverified payment links.",
        "fake_job_internship": "This matches fake job/internship scam patterns (upfront registration/laptop/training fees or instant WhatsApp hiring). Real employers do not charge candidates.",
        "upi_payment_fraud": "Strong UPI/QR fraud indicators: entering your UPI PIN only authorizes debits, never incoming refunds, cashback, or marketplace payments.",
        "otp_account_security": "High account-takeover risk: sharing OTPs, 2FA codes, CVVs, or remote-access codes (AnyDesk/TeamViewer) exposes your bank and accounts.",
        "identity_theft_impersonation": "Possible impersonation of authorities ('digital arrest'), banks, or recruiters. Verify via official helpline numbers, never caller-provided links.",
        "social_engineering": "Artificial urgency and secrecy cues suggest social-engineering pretexting. Slow down and confirm through an independent channel.",
    },
    "26_59": {
        "safe_benign": "No clear cyber-threat indicator stood out. As automated checks are advisory, still verify financial or credential requests independently.",
        "insults_name_calling": "Hostile or insulting communication detected. Document and disengage via platform moderation controls.",
        "harassment": "Persistent harassment indicators detected. Preserve records and escalate via platform, HR, or cybercrime channels if needed.",
        "threatening_language": "Threatening language detected. Save evidence and report to appropriate authorities or workplace security.",
        "repeated_targeted_abuse": "Sustained targeted abuse indicators detected. Maintain logs and block/report the source.",
        "discriminatory_hateful": "Hate or discriminatory content detected. Preserve evidence and report through relevant moderation or legal channels.",
        "emotional_intimidation": "Emotional coercion or extortion-style pressure detected. Do not yield to threats; document and seek advice.",
        "manipulative_communication": "Manipulative secrecy or coercion cues detected. Avoid private off-platform compliance and verify independently.",
        "unsafe_pii_request": "Request for sensitive identity documents (Aadhaar/PAN/passport/address) detected. Share IDs only via verified official portals.",
        "online_scam": "Likely advance-fee, investment, utility disconnection, or courier scam. Never pay clearance/processing fees via unsolicited links.",
        "fake_job_internship": "Indicators of recruitment fraud (upfront deposits, paid starter kits, or unverified offer letters). Verify via the company's official career portal.",
        "upi_payment_fraud": "UPI collect/QR scam pattern detected. Approving a collect request or entering a UPI PIN debits your account; it never credits refunds.",
        "otp_account_security": "Credential/remote-access compromise risk. Never share OTPs, banking passwords, or AnyDesk/TeamViewer access with callers.",
        "identity_theft_impersonation": "Impersonation pattern detected (police/'digital arrest', RBI/tax notice, or fake CEO/colleague wire request). Confirm via known official numbers.",
        "social_engineering": "Pretexting and urgency cues detected (e.g., MFA fatigue or urgent bypass requests). Verify out-of-band with your IT/finance team.",
    },
    "60_plus": {
        "safe_benign": "This message looks calm and safe. Even so, never share bank details, OTP numbers, or passwords unless you are 100% sure who you are speaking with.",
        "insults_name_calling": "This message is rude and disrespectful. You do not need to reply—block the sender or ask a family member to help.",
        "harassment": "Someone is bothering you repeatedly. Please block the contact and show a trusted family member.",
        "threatening_language": "This message sounds threatening. Please do not reply or send money—show a family member or call local police right away.",
        "repeated_targeted_abuse": "Repeated unkind messages are not acceptable. Ask a family member to help block and report the sender.",
        "discriminatory_hateful": "This message uses unfair or hateful words. You can block the sender and report it.",
        "emotional_intimidation": "This message tries to frighten or guilt you. Pause, take a breath, and talk to a family member before doing anything.",
        "manipulative_communication": "If someone insists you keep a call or message secret from your family, stop immediately—this is a classic scammer trick.",
        "unsafe_pii_request": "Someone is asking for private details like your Aadhaar, PAN, address, or photos. Never send ID photos over WhatsApp or unknown links.",
        "online_scam": "This looks like a scam (such as fake KYC expiry, pension/subsidy bonus, electricity shutoff, or virus warning). Do NOT click links or pay any fee.",
        "fake_job_internship": "Be careful—offers asking for upfront fees or personal bank details are scams. Check with a family member before responding.",
        "upi_payment_fraud": "Important: You NEVER need to enter your UPI PIN or scan a QR code to receive money or a refund. Entering your PIN takes money OUT of your bank.",
        "otp_account_security": "STOP: Never read out an OTP number from your SMS, and never install AnyDesk or TeamViewer for anyone calling you on the phone.",
        "identity_theft_impersonation": "WARNING: Real Police, CBI, RBI, or Bank officers NEVER put anyone under 'digital arrest' on video calls or ask you to transfer money for safety. Hang up and call a family member.",
        "social_engineering": "Scammers use fake emergencies ('act in 15 minutes' or 'your relative is in trouble') so you panic. Hang up and call your family directly on their saved number.",
    },
}

# Map legacy and role tiers cleanly onto the 5 core age/audience templates
TIER_ALIAS_MAP: dict[str, str] = {
    "7_10": "7_12",
    "7_12": "7_12",
    "11_13": "13_17",
    "13_17": "13_17",
    "14_17": "13_17",
    "18_25": "18_25",
    "26_59": "26_59",
    "60_plus": "60_plus",
    "adult": "26_59",
    "professional": "26_59",
    "parent": "26_59",
    "teacher": "26_59",
    "senior": "60_plus",
    "young_adult": "18_25",
    "teen": "13_17",
    "child": "7_12",
}

AI_DISCLAIMER = (
    "KidShield uses automated language analysis to highlight possible safety and cyber-threat signals. "
    "It cannot determine intent with 100% certainty—always verify financial, identity, or urgent requests through official channels or trusted people."
)


@dataclass(frozen=True)
class ExplanationOutput:
    category_label: str
    explanation: str
    suggested_actions: list[str]
    disclaimer: str


def generate_explanation(
    category: str,
    age_group: str = "13_17",
    is_uncertain: bool = False,
    benign_context_cues: bool = False,
) -> ExplanationOutput:
    tier = TIER_ALIAS_MAP.get(age_group, "26_59")
    label = CATEGORY_LABELS.get(category, "Potential digital safety concern")
    base_text = TIER_MESSAGES[tier].get(
        category,
        TIER_MESSAGES[tier]["online_scam"],
    )

    if benign_context_cues and category == "safe_benign":
        base_text += " It appears to be from an educational discussion, story, or lighthearted joke."
    elif is_uncertain:
        base_text += (
            " Automated confidence is modest here, so treat this as a cautious signal rather than proof "
            "and double-check independently if anything feels suspicious."
        )

    actions = SUGGESTED_ACTIONS.get(
        category,
        SUGGESTED_ACTIONS["safe_benign"]
        if category == "safe_benign"
        else SUGGESTED_ACTIONS["default_harmful"],
    )

    return ExplanationOutput(
        category_label=label,
        explanation=base_text,
        suggested_actions=list(actions),
        disclaimer=AI_DISCLAIMER,
    )
