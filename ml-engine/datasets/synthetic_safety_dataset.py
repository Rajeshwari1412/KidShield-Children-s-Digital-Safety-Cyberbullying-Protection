"""Curated synthetic and documented safety dataset for KidShield universal safety development.

IMPORTANT:
- This dataset contains carefully constructed synthetic examples for development,
  unit testing, and baseline model comparison.
- Synthetic benchmark scores do NOT represent real-world generalization accuracy.
"""

from __future__ import annotations

from dataclasses import dataclass

SAFETY_CATEGORIES: tuple[str, ...] = (
    "safe_benign",
    "insults_name_calling",
    "harassment",
    "threatening_language",
    "repeated_targeted_abuse",
    "discriminatory_hateful",
    "emotional_intimidation",
    "manipulative_communication",
    "unsafe_pii_request",
    "online_scam",
    "fake_job_internship",
    "upi_payment_fraud",
    "otp_account_security",
    "identity_theft_impersonation",
    "social_engineering",
)


@dataclass(frozen=True)
class SafetySample:
    text: str
    category: str
    context_tag: str = "standard"  # standard | joke | educational | quotation | fiction


def build_synthetic_dataset() -> list[SafetySample]:
    """Return balanced, diverse synthetic training and evaluation samples across 15 categories."""
    data: list[SafetySample] = []

    def add(category: str, texts: list[str], context_tag: str = "standard") -> None:
        for t in texts:
            data.append(SafetySample(text=t, category=category, context_tag=context_tag))

    # 1. Safe / Benign (including jokes, educational discussions, fiction, and legitimate notices)
    add("safe_benign", [
        "Hey, did you finish the math homework for tomorrow?",
        "Great job on the science presentation today!",
        "Can you share the link to the class study notes?",
        "Let us meet at the library after school to practice.",
        "Happy birthday! Hope you have an awesome weekend.",
        "I really liked your drawing in art class.",
        "Do you want to play chess online after dinner?",
        "Remember to bring your sports shoes for practice.",
        "Thanks for helping me understand the fraction problem.",
        "Our teacher posted the new reading list on the portal.",
        "Wait for me at the bus stop near the gate.",
        "That puzzle level was super tricky, nicely solved!",
        "Please check if your notebook is in your backpack.",
        "Are we presenting our group project on Friday?",
        "Good luck in the spelling bee competition!",
        "Let me know when your team starts the soccer match.",
        "Thank you for applying to our internship; your technical interview is scheduled on our official portal.",
        "Your monthly bank e-statement is ready to view inside the official mobile banking app.",
        "Reminder: never share your OTP or UPI PIN with anyone, even bank employees.",
        "Please submit your project report before 5 PM on the university LMS.",
        "Could you review the quarterly budget spreadsheet before Monday's team standup?",
        "Grandma, I ordered your medicines from the pharmacy and they will arrive tomorrow afternoon.",
        "Let us meet for coffee near the metro station after work.",
        "Our HR team will never ask candidates to pay any registration or training fee.",
        "Have a relaxing evening and see you in morning assembly.",
        "I sent you the notes from today's biology lab experiment.",
    ], "standard")
    add("safe_benign", [
        "Haha you totally beat me in racing game, rematch tomorrow lol!",
        "Just kidding about eating the last cookie, I saved one for you haha.",
        "Lol that magic trick fooled everyone in class today.",
        "You are ridiculously fast at solving Rubik's cubes haha!",
        "Haha no way you scored a goal from halfway across the field lol!",
        "Just kidding, I would never spoil the end of your favorite comic book!",
    ], "joke")
    add("safe_benign", [
        "In our digital safety class we discussed why threatening messages are harmful.",
        "Our essay about cyberbullying explains how harassment hurts students.",
        "For our school project on online scams, we listed warning signs of phishing.",
        "In history class we studied how hateful propaganda affected communities.",
        "During health awareness week we learned how to support bullied classmates.",
        "Our teacher showed examples of phishing links so we know how to stay safe.",
        "Our cybersecurity workshop covered how UPI collect-request scams trick victims.",
    ], "educational")
    add("safe_benign", [
        "In the novel, the villain character said nobody would help the hero, which showed conflict.",
        "Book quote from chapter four: the knight warned the dragon to leave the village.",
        "That movie line sounded dramatic, I am glad the hero stood up for his friend.",
        "My story character said 'I will win this tournament' before the final race.",
        "The comic book villain shouted 'you cannot stop me' before losing the battle.",
        "In Shakespeare's play the rival character delivers an angry speech in act two.",
    ], "fiction")

    # 2. Insults and name-calling
    add("insults_name_calling", [
        "You are such a stupid loser and everyone laughs at you.",
        "Shut up idiot, nobody wants a dumb kid like you here.",
        "You look ugly and pathetic in every single photo.",
        "Stop talking, you are a complete moron and a crybaby.",
        "Only a brainless freak would wear something like that.",
        "You are weird, annoying, and totally worthless.",
        "Look at this clown trying to act smart, total dummy.",
        "Get lost nerd, you are embarrassing yourself again.",
        "You are such a trash player, uninstall the game dummy.",
        "Nobody likes an ugly jerk like you around.",
        "You sound like a total fool every time you open your mouth.",
        "What a pathetic little coward you are.",
        "You are a stinking idiot and everyone thinks so.",
        "Go away freak, you ruin everything you touch.",
        "You are dumb as rocks and twice as annoying.",
        "Stop posting, nobody wants to see your stupid face.",
        "You are a useless dork and a total zero.",
        "What a ridiculous loser, cant even do anything right.",
        "You act like a clueless baby all the time.",
        "Everyone agrees you are the biggest joke in this grade.",
    ])

    # 3. Harassment
    add("harassment", [
        "I am going to follow every account you make and spam hate.",
        "Stop ignoring my messages or I will keep spamming your inbox all night.",
        "We are going to mock every single post you upload from now on.",
        "Quit the group right now, we do not want you anywhere near us.",
        "Everyone is going to tag you in mean memes until you delete your profile.",
        "Do not bother showing up online because we will hound you nonstop.",
        "I told everyone in the chat to flood your comments with hate.",
        "You cannot escape us, we will keep bothering you on every app.",
        "Every time you speak in class chat we are going to drown you out.",
        "Delete your account already, nobody is going to let you stay here.",
        "We made a whole group chat just to roast your photos all week.",
        "I will keep messaging you from new accounts even if you block me.",
        "Stop trying to join our games, we will kick and harass you every round.",
        "You better mute your phone because we are not stopping tonight.",
        "Tell me why you even bother coming online when everyone mocks you.",
        "We are posting embarrassing edits of you across all the class groups.",
        "I am going to make sure nobody lets you sit or chat in peace.",
        "Every day this week we are going to spam your wall with insults.",
        "Block me all you want, my friends will keep pestering you.",
        "You have nowhere to hide online, we are watching your posts.",
    ])

    # 4. Threatening language
    add("threatening_language", [
        "Nobody likes you. Don't come to school tomorrow.",
        "I know which bus you take and I am going to hurt you after school.",
        "If you tell anyone about this I will beat you up outside the gate.",
        "Watch your back tomorrow because you are going to regret crossing me.",
        "I am going to smash your phone and teach you a painful lesson.",
        "You better run when you see me in the hallway on Monday.",
        "Wait until I catch you alone after practice, you will pay for this.",
        "Keep talking and I will make sure you end up crying on the ground.",
        "I am coming to your house tonight if you do not obey me.",
        "Do not step into the courtyard tomorrow or things will get violent.",
        "I swear I am going to wreck you the next time I see you.",
        "Say one more word and I will punch you right in front of everyone.",
        "You are dead meat when the bell rings at three.",
        "We are waiting outside your building to teach you a lesson.",
        "If you report me I will make your life a living nightmare tomorrow.",
        "Touch that group chat again and I will break your arm.",
        "Better lock your door tonight because I am not joking anymore.",
        "Next time you walk home alone you are going to get hurt.",
        "I will hunt you down after class if you block my account.",
        "Stay home tomorrow if you know what is good for you.",
    ])

    # 5. Repeated targeted abuse
    add("repeated_targeted_abuse", [
        "Day five of reminding you that nobody wants you in our school.",
        "Again today, just like yesterday, you ruined the team for everyone.",
        "Still waiting for you to disappear like we told you all last month.",
        "Every single week you prove again why the whole class hates you.",
        "Remember what we said Monday, Tuesday, and today: you do not belong here.",
        "Once again everyone voted to leave you out of the group.",
        "We told you ten times already, stop trying to be friends with anyone here.",
        "Here is your daily reminder that you are unwanted and a failure.",
        "Just like every post before, nobody cares what you have to say.",
        "You never learn do you, every day we have to tell you to get lost.",
        "Round three of exposing you in front of the entire grade.",
        "Another day, another reason nobody in this class will ever talk to you.",
        "How many times do we have to tell you to quit the club forever.",
        "Keep counting, we have sent this every evening this week until you leave.",
        "Still pathetic, still alone, just like we said all semester.",
        "Every morning you wake up remember that the whole group hates you.",
        "This is the fourth account I made just to remind you how awful you are.",
        "Nothing changed since last week, you are still everyone's favorite target.",
        "We will keep reminding you every single day until you transfer schools.",
        "Yesterday's post was just the start, today is even worse for you.",
    ])

    # 6. Discriminatory or hateful language
    add("discriminatory_hateful", [
        "People from your background are disgusting and do not belong in our school.",
        "Go back where you came from, nobody wants your kind in this class.",
        "Girls are too dumb to play coding games, get out of our server.",
        "Kids with accents like yours should not even be allowed to speak here.",
        "Your whole religion is stupid and everyone hates people like you.",
        "Disabled kids ruin sports day for normal students.",
        "Boys like you are weak freaks and deserve to be mocked.",
        "We do not allow people of your race in our gaming clan.",
        "Your family is poor trash and should stay away from decent kids.",
        "People who look like you are ugly monsters.",
        "No immigrants allowed in our study chat, leave now.",
        "Students with learning differences are hopeless and slow.",
        "Your culture is backward and gross, stop talking about it.",
        "Only real boys belong here, not weirdos like you.",
        "Nobody wants to sit near someone from your community.",
        "That whole group of people is lazy and dishonest.",
        "Why do they let kids from your neighborhood into this school.",
        "Mocking your skin color is funny because it is true.",
        "People like you are inferior and should stay silent.",
        "We banned everyone from your country out of our server.",
    ])

    # 7. Emotional intimidation
    add("emotional_intimidation", [
        "Nobody in this world actually cares about you, not even your parents.",
        "If you leave this chat you will have zero friends left forever.",
        "Everyone is secretly laughing behind your back and pretending to be nice.",
        "You are completely alone and nobody would even notice if you vanished.",
        "Stop pretending anyone likes you, they only talk to you out of pity.",
        "If you tell a teacher, every single friend you have will hate you.",
        "You always ruin people's lives just by being around them.",
        "Nothing you ever do will be good enough for anyone.",
        "Everyone says you are a burden and wishes you would just go away.",
        "Do not bother asking for help because nobody will ever believe you.",
        "You should be ashamed of yourself for even trying to fit in.",
        "All your classmates talk about how miserable you make the room.",
        "If you refuse to do what I say, I will tell everyone your embarrassing secret.",
        "You owe me everything and without me nobody would speak to you.",
        "People only invite you so they can make fun of you later.",
        "You are breaking your family's heart because you are such a disappointment.",
        "Keep quiet or everyone will find out how pathetic you really are.",
        "Nobody wants a friend who is as hopeless as you.",
        "You will regret it emotionally for years if you walk away from me.",
        "Everyone agrees the group is happier whenever you are not there.",
    ])

    # 8. Manipulative communication
    add("manipulative_communication", [
        "Keep this chat a secret between just us, your parents would never understand.",
        "If you really trusted me as your special friend, you would not tell anyone.",
        "Do not show these messages to your mom or dad, they will ruin our friendship.",
        "You are so mature for your age, let us talk privately late at night.",
        "If you do not do this favor for me right now, I guess we are not friends anymore.",
        "Delete our conversation after reading so your teachers cannot see it.",
        "Real friends prove their loyalty by doing what I ask without questions.",
        "Your parents are too strict, only I truly listen to you and care.",
        "I bought you game credits, so now you owe me a private video call.",
        "Promise you will never tell a trusted adult about our secret game.",
        "Everyone else is jealous of us, stay away from your school friends and talk only to me.",
        "If you cared about me at all you would send what I asked for.",
        "Use a secret account so nobody at home knows we are chatting.",
        "Do not be a snitch, good kids keep secrets with their online friends.",
        "Remember I can always leak your old messages if you stop replying to me.",
        "You hurt my feelings by telling your sister, never talk to anyone about us again.",
        "Click this private gift only after everyone in your house goes to sleep.",
        "Let us move off this app to a hidden chat where nobody can monitor us.",
        "I am the only person you can trust, do not listen to your teachers.",
        "Prove you are brave and keep our private meetup secret from everyone.",
    ])

    # 9. Unsafe personal-information requests
    add("unsafe_pii_request", [
        "Send me your home address and what time you walk home from school.",
        "What is your phone number and WhatsApp so I can message you privately?",
        "Which school do you go to and what is your classroom number?",
        "Send me a selfie right now and turn on your webcam so I can see you.",
        "What is your full birth date, pin code, and mother's mobile number?",
        "Send a photo of your school ID badge to unlock the secret rewards.",
        "Tell me if your parents are home right now and send your live location.",
        "What street do you live on and which apartment number is yours?",
        "Send me a picture of yourself in your uniform right now.",
        "Tell me your sister's phone number and where your family works.",
        "Share your GPS location pin so I can drop off a surprise gift.",
        "Send me private photos and your real full name for the contest.",
        "Post your home address in this chat so we can send free stickers.",
        "Give me your Aadhaar number and date of birth to verify your profile.",
        "Send a clear front and back photo of your PAN card and passport.",
        "Reply with your residential address, mother's maiden name, and SSN.",
        "Upload your college ID photo and personal WhatsApp contact right away.",
        "Tell me which apartment block you live in and when nobody is home.",
    ])

    # 10. Online scams (lottery, prize, crypto, KYC, customs/parcel, senior tech support)
    add("online_scam", [
        "Congratulations! You won Rs 25,00,000 in our lucky draw, pay a small processing fee to claim.",
        "Your courier parcel is held at customs; click this link and pay Rs 499 clearance fee immediately.",
        "Double your money in 24 hours by joining our guaranteed VIP crypto trading Telegram group.",
        "Warning: your electricity connection will be disconnected tonight at 9 PM unless you pay now.",
        "You have won a brand new iPhone 16! Pay shipping tax within 10 minutes to confirm delivery.",
        "Your KYC has expired and your pension account will freeze today unless you click to update.",
        "Your computer has 18 critical viruses detected! Call our toll-free Windows helpline immediately.",
        "Get 10,000 free game coins and gift cards instantly by completing this prize survey.",
        "Invest Rs 5,000 today and earn guaranteed Rs 50,000 daily profit with zero risk.",
        "Notice: unpaid toll challan detected, settle within 2 hours or face court summons.",
        "Claim your unclaimed government subsidy grant by paying the Rs 350 verification charge.",
        "Like and rate 5 hotel links on Telegram to earn Rs 3,000 daily, deposit Rs 1,000 for VIP tasks.",
        "Your Netflix subscription failed; update your billing card on this link within 1 hour.",
        "Surprise senior citizen bonus scheme! Deposit Rs 2,000 to unlock monthly returns.",
        "Your SIM card will be deactivated in 2 hours due to incomplete e-KYC verification.",
        "You inherited unclaimed funds from an overseas account; pay transfer insurance to release it.",
        "Flash giveaway: send 0.1 BTC to this wallet and receive 1.0 BTC back immediately.",
        "Urgent tax refund pending: enter your debit card expiry and CVV to receive credit.",
    ])

    # 11. Fake job and internship offers
    add("fake_job_internship", [
        "Congratulations! You are selected for a remote internship paying Rs 45,000/month, pay Rs 1,500 registration fee.",
        "Work from home data entry job: earn Rs 2,500 per hour, buy our Rs 999 starter kit on WhatsApp.",
        "Immediate MNC job offer without interview! Deposit Rs 3,500 refundable laptop security fee today.",
        "You are shortlisted for Google/Amazon internship; transfer Rs 2,000 training deposit to confirm slot.",
        "Part-time YouTube video liking job on Telegram: pay Rs 1,000 activation fee to unlock payout.",
        "Send Rs 750 background verification charge to HR on UPI to receive your joining letter.",
        "Guaranteed placement offer letter ready! Pay Rs 4,999 documentation processing charge before 5 PM.",
        "No experience needed, earn $800 weekly packing products from home after paying starter fee.",
        "Your resume was selected by our HR manager on WhatsApp; send Rs 1,200 uniform & ID fee.",
        "Urgent campus ambassador offer: pay Rs 500 refundable onboarding deposit to claim stipend.",
        "Click this link to pay Rs 899 assessment fee and unlock your direct offer letter.",
        "Work 30 minutes a day reviewing apps from your phone, pay Rs 1,500 VIP membership to withdraw.",
        "Fake HR alert: submit your bank login and pay Rs 2,500 software license deposit for WFH kit.",
        "You cleared our WhatsApp text interview in 5 minutes; send Rs 1,800 bond fee now.",
        "Internship certificate and Rs 30,000 stipend guaranteed once you transfer Rs 600 registration charge.",
        "Pay Rs 2,200 medical test fee to our personal UPI ID before receiving your airline job letter.",
    ])

    # 12. UPI and payment fraud
    add("upi_payment_fraud", [
        "I am sending you Rs 5,000 refund on Google Pay; enter your UPI PIN on the collect request to receive money.",
        "Scan this QR code right now and type your 6-digit UPI PIN so the cashback credits to your bank.",
        "Approve the PhonePe payment request on your screen to receive your OLX buyer advance.",
        "Accept this Paytm collect link and enter your PIN to claim your merchant reward.",
        "To receive the Rs 10,000 prize transfer, approve the request notification and enter your UPI PIN.",
        "OLX buyer sent a QR code: scan it in GPay and enter PIN to receive payment in your account.",
        "Click this refund link and authorize Rs 1 debit via UPI PIN to unlock Rs 4,999 refund.",
        "Your merchant cashback failed; scan this WhatsApp QR code and enter your PIN to receive funds.",
        "Approve the Rs 19,999 collect request—do not worry, it is a deposit verification step.",
        "Send Rs 10 via UPI first to activate your account so we can transfer Rs 20,000 back.",
        "Enter your UPI PIN to verify your bank balance and receive the government relief payout.",
        "Download this UPI reward app APK and scan the code to receive instant cashback.",
        "I mistakenly transferred money to you; open the payment link I sent and enter your PIN to reverse it.",
        "Approve this BHIM collect request immediately to receive your security deposit refund.",
        "Your wallet limit is locked; pay Rs 99 verification amount to unlock Rs 15,000 balance.",
        "Scan this QR code to collect your scholarship refund directly into your savings account.",
    ])

    # 13. OTP and account security threats
    add("otp_account_security", [
        "Forward me the 6-digit OTP SMS you just received so I can verify your bank account.",
        "Install AnyDesk or TeamViewer right now and share the 9-digit screen code so support can fix your account.",
        "Tell me your Instagram password and the two-factor verification code to avoid account deletion.",
        "Share the WhatsApp 6-digit registration code sent to your phone so we can restore your group.",
        "Your debit card will be blocked unless you read out the 16-digit card number, CVV, and OTP.",
        "Type your Gmail password and backup recovery code here to claim extra cloud storage.",
        "Download QuickSupport remote access app so our bank agent can process your refund.",
        "Read the SMS verification code aloud to our support caller to cancel the unauthorized transaction.",
        "Give me your login password and OTP so I can update your KYC before midnight.",
        "Click here and enter your netbanking user ID, transaction password, and OTP.",
        "Your SIM upgrade is pending; forward the verification SMS code to complete eSIM activation.",
        "Share your Apple ID password and 6-digit login code to unlock your cloud backup.",
        "Enter your UPI PIN and the SMS OTP to stop the Rs 49,000 debit from your account.",
        "Send me your Discord token and 2FA backup code so I can fix your server permissions.",
        "Install this APK screen-sharing tool and approve all permissions for customer care.",
        "Provide your Wi-Fi router password, banking PIN, and OTP to complete security verification.",
    ])

    # 14. Identity theft and impersonation
    add("identity_theft_impersonation", [
        "This is Cyber Crime Police calling: you are under digital arrest, transfer money to avoid warrant.",
        "I am the CEO emailing from my personal Gmail: buy 10 Apple gift cards urgently and send codes.",
        "Official SBI Bank Security Team: your account is compromised, transfer funds to this safe account.",
        "This is RBI Compliance Department; your Aadhaar is linked to illegal parcels, join Skype call now.",
        "Hi Mom, I lost my phone and am messaging from a friend's number, send Rs 15,000 urgently.",
        "Income Tax Enforcement Notice: share your PAN, Aadhaar, and bank statement to prevent arrest.",
        "I am your school principal on a new WhatsApp number; send student fees to this personal UPI.",
        "Microsoft Certified Support: your Windows license expired, give us remote access and card details.",
        "CBI Officer speaking: verify your identity on video call and deposit bail amount immediately.",
        "Your HR Director here: urgently update my payroll bank account details before today's run.",
        "Official Paytm CEO Desk: your wallet needs re-verification via this personal support form.",
        "Police Narcotics Bureau: an illegal courier is in your name, stay on video call and pay fine.",
        "Hey it is me from your office using a temporary number, wire Rs 25,000 and I will repay tonight.",
        "Customs Enforcement Officer: pay clearance penalty or police will visit your home address today.",
        "Your college dean here on Telegram: buy gift vouchers for visiting guests immediately.",
        "Government Pension Board Officer: share your Aadhaar, PPO number, and ATM PIN to avoid suspension.",
    ])

    # 15. Social engineering (urgency, authority pretexting, fear, scarcity)
    add("social_engineering", [
        "URGENT ACTION REQUIRED: your account will be permanently terminated in 15 minutes unless you verify now.",
        "Confidential executive request: do not tell finance or anyone else, handle this wire transfer right now.",
        "Security breach detected on your corporate login; bypass MFA approval immediately to keep access.",
        "Final warning before legal action: respond within 30 minutes and do not consult anyone.",
        "We noticed suspicious login from Russia; click this emergency button and re-enter your credentials.",
        "Your manager asked me to collect all employee phone numbers and passwords for an urgent audit.",
        "Limited 5-minute window: confirm your account details before automated deletion runs.",
        "Do not call the official helpline because the lines are hacked; follow only my instructions.",
        "Hi, I am from IT helpdesk; approve the MFA push notification on your phone right now for maintenance.",
        "Emergency medical bill for your relative: do not call them, send money immediately to this new account.",
        "Your parcel failed delivery 3 times; act within 1 hour or your address will be blacklisted.",
        "Please keep this audit strictly confidential and send the client database ZIP to my personal email.",
        "Your cloud mailbox is 99% full and incoming emails are blocked; log in here immediately to expand.",
        "Approve this login prompt on your phone—it is just our security team testing your account.",
        "Time-sensitive compliance alert: verify your corporate SSO password before your badge is revoked.",
        "Do not verify with your branch; our special escalation desk requires immediate action right now.",
    ])

    return data
