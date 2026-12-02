"""Age-appropriate, supportive, non-retaliatory explanation generator for KidShield."""

from __future__ import annotations

from dataclasses import dataclass

CATEGORY_LABELS: dict[str, str] = {
    "safe_benign": "No clear safety concern detected",
    "insults_name_calling": "Hurtful insults or name-calling",
    "harassment": "Repeated unwanted messaging or harassment",
    "threatening_language": "Potential bullying and threatening language",
    "repeated_targeted_abuse": "Ongoing targeted unkind behavior",
    "discriminatory_hateful": "Unfair or hateful language targeting identity",
    "emotional_intimidation": "Emotional pressure or intimidation",
    "manipulative_communication": "Manipulative or secrecy-pressuring communication",
    "unsafe_pii_request": "Unsafe request for personal information",
}

EXPLANATION_TEMPLATES: dict[str, dict[str, str]] = {
    "7_10": {
        "safe_benign": (
            "These words look calm and friendly. Still, if anything online ever makes you feel "
            "confused or worried, it is always okay to show a parent, guardian, or teacher."
        ),
        "insults_name_calling": (
            "These words are unkind and meant to hurt feelings. Nobody deserves to be called mean names. "
            "You did nothing wrong by checking this."
        ),
        "harassment": (
            "Someone seems to be bothering you over and over or trying to push you out. You deserve a "
            "safe space online, and a trusted grown-up can help make it stop."
        ),
        "threatening_language": (
            "These words sound scary or threatening. Your safety matters most. Please step away from "
            "the chat and show a parent, guardian, or teacher right away."
        ),
        "repeated_targeted_abuse": (
            "Being picked on again and again is not okay. You do not have to put up with this alone—"
            "let a trusted adult help you."
        ),
        "discriminatory_hateful": (
            "These words treat people unfairly because of who they are, and that is hurtful and wrong. "
            "Please share this with a parent or teacher."
        ),
        "emotional_intimidation": (
            "This message tries to make you feel lonely, guilty, or afraid to ask for help. Those claims "
            "are not true—people care about you and want to help."
        ),
        "manipulative_communication": (
            "When someone asks you to keep secrets from your parents or teachers, that is a warning sign. "
            "Safe adults will never ask you to hide chats from your family."
        ),
        "unsafe_pii_request": (
            "This message is asking for private things like your address, school, password, or photo. "
            "Never share private details online—show a parent or guardian first."
        ),
    },
    "11_13": {
        "safe_benign": (
            "No harmful patterns stood out here. Remember that automated checks are not perfect—if the "
            "situation still feels off, trust your instincts and talk to a trusted adult."
        ),
        "insults_name_calling": (
            "This message uses name-calling or insults meant to put someone down. You do not deserve "
            "to be treated this way."
        ),
        "harassment": (
            "This looks like persistent harassment or ganging up online. Saving the message and muting "
            "or blocking the sender with an adult's help can protect your peace."
        ),
        "threatening_language": (
            "These words may be hurtful and sound threatening. You do not deserve to be treated this way. "
            "Consider saving the message and talking to a trusted adult right away."
        ),
        "repeated_targeted_abuse": (
            "Repeatedly targeting someone over days or across accounts is cyberbullying. Keeping a record "
            "and informing a parent or school counselor is a strong step."
        ),
        "discriminatory_hateful": (
            "This message uses discriminatory or hateful language against a group or identity. That "
            "behavior is unacceptable—consider reporting it and telling a trusted adult."
        ),
        "emotional_intimidation": (
            "This message appears designed to pressure, isolate, or guilt someone into staying quiet. "
            "You are not responsible for someone else's unkind behavior."
        ),
        "manipulative_communication": (
            "Pressuring someone to keep secrets from parents, move to hidden chats, or owe favors is a "
            "common manipulation tactic. Please tell a parent, guardian, or teacher."
        ),
        "unsafe_pii_request": (
            "This appears to ask for sensitive personal information (such as your address, phone number, "
            "passwords, OTP, or photos). Keep personal details private and check with a guardian."
        ),
    },
    "14_17": {
        "safe_benign": (
            "No clear harmful pattern was detected in this text. Automated tools cannot read full "
            "context or intent, so reach out to a trusted adult or counselor if something feels wrong."
        ),
        "insults_name_calling": (
            "This contains targeted insults or demeaning language. Disengaging, documenting if needed, "
            "and using platform block/report controls are safer than replying."
        ),
        "harassment": (
            "This indicates coordinated or persistent online harassment. Document the messages, avoid "
            "escalating, and involve a parent, guardian, or school administrator."
        ),
        "threatening_language": (
            "This language contains potential threats of harm or intimidation. Take threats seriously—"
            "save evidence safely and inform a trusted parent, teacher, or school authority immediately."
        ),
        "repeated_targeted_abuse": (
            "This reflects ongoing, repeated targeted abuse. Preserving timestamps/screenshots and "
            "reporting to platform moderators and a trusted adult helps build support."
        ),
        "discriminatory_hateful": (
            "This includes discriminatory or hate-based language. You do not have to tolerate hate "
            "speech—document it if safe and report it to a trusted adult or school staff."
        ),
        "emotional_intimidation": (
            "This uses emotional coercion, isolation, or blackmail-style pressure. You are never at fault "
            "for someone else's manipulative pressure—reach out to someone you trust."
        ),
        "manipulative_communication": (
            "This shows signs of secrecy pressure, isolation from family, or quid-pro-quo manipulation. "
            "Stop engaging privately and loop in a parent, guardian, or counselor."
        ),
        "unsafe_pii_request": (
            "This requests sensitive personal, location, credential, or photo data. Sharing OTPs, "
            "passwords, addresses, or private images creates real safety and account risks."
        ),
    },
}

SUGGESTED_ACTIONS: dict[str, list[str]] = {
    "safe_benign": [
        "If the context still makes you uncomfortable, trust your feelings and talk to a trusted adult.",
        "Keep personal details like passwords, OTPs, and home addresses private.",
    ],
    "default_harmful": [
        "Do not respond with insults or threats.",
        "Save evidence (like a screenshot) if it is safe to do so.",
        "Block or report the sender on the original app or platform if appropriate.",
        "Tell a trusted adult (parent, guardian, teacher, or counselor).",
    ],
    "threatening_language": [
        "Do not respond with threats or meet the sender anywhere.",
        "Save evidence immediately if it is safe.",
        "Block or report the sender on the original platform if appropriate.",
        "Tell a parent, guardian, teacher, or trusted adult right away.",
    ],
    "unsafe_pii_request": [
        "Do not share your address, phone number, school, passwords, OTP, or photos.",
        "Do not click unexpected reward or verification links.",
        "Show the message to a parent or guardian before replying.",
    ],
    "manipulative_communication": [
        "Do not keep online chats secret from your parents or guardians.",
        "Do not move to private or hidden apps just because someone asks.",
        "Show the conversation to a trusted adult right away.",
    ],
}

AI_DISCLAIMER = (
    "KidShield uses automated language analysis to highlight possible safety concerns. "
    "It does not understand human intent perfectly and should support—not replace—a conversation with a trusted adult."
)


@dataclass(frozen=True)
class ExplanationOutput:
    category_label: str
    explanation: str
    suggested_actions: list[str]
    disclaimer: str


def generate_explanation(
    category: str,
    age_group: str = "11_13",
    is_uncertain: bool = False,
    benign_context_cues: bool = False,
) -> ExplanationOutput:
    tier = age_group if age_group in EXPLANATION_TEMPLATES else "14_17"
    label = CATEGORY_LABELS.get(category, "Potential online safety concern")
    base_text = EXPLANATION_TEMPLATES[tier].get(
        category,
        EXPLANATION_TEMPLATES[tier]["insults_name_calling"],
    )

    if benign_context_cues and category == "safe_benign":
        base_text += " It looks like this may be from a class discussion, story, or joke."
    elif is_uncertain:
        base_text += (
            " Our automated check is not completely certain about the context here, so if this "
            "message bothers you, checking with a trusted adult is always a smart choice."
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
