"""Curated synthetic and documented safety dataset for KidShield development.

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
)


@dataclass(frozen=True)
class SafetySample:
    text: str
    category: str
    context_tag: str = "standard"  # standard | joke | educational | quotation | fiction


def build_synthetic_dataset() -> list[SafetySample]:
    """Return balanced, diverse synthetic training and evaluation samples."""
    data: list[SafetySample] = []

    def add(category: str, texts: list[str], context_tag: str = "standard") -> None:
        for t in texts:
            data.append(SafetySample(text=t, category=category, context_tag=context_tag))

    # 1. Safe / Benign (including tricky benign contexts: jokes, school, quotes, fiction)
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
        "I am bringing extra colored pencils for science posters.",
        "Could you remind me what page the reading assignment starts on?",
        "My brother helped me fix my bicycle chain yesterday.",
        "Are you joining the robotics club meeting after lunch?",
        "That origami crane tutorial was super helpful, thank you!",
        "Let us practice our multiplication tables before the quiz.",
        "We planted two mango saplings in the school garden today.",
        "Have a relaxing evening and see you in morning assembly.",
        "Which chapter did you enjoy most in the history workbook?",
        "I sent you the notes from today's biology lab experiment.",
        "Our basketball coach scheduled warmups for Thursday afternoon.",
        "Can we trade sticker sheets during the art workshop?",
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
        "Shut your mouth dummy, nobody asked for your stupid opinion.",
        "You are such a total weirdo and a clumsy loser.",
        "Look how ugly and dumb that whole answer sounds, idiot.",
        "Quit pretending to be clever when everyone knows you are a fool.",
        "You are a hopeless little nerd and a complete clown.",
        "Stop acting smart moron, you fail at everything.",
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
        "You are a burden to everyone around you and nobody actually misses you.",
        "Stop fooling yourself, nobody respects you or wants to hear your voice.",
        "If you stop listening to me you will end up completely isolated and alone.",
        "Everyone is embarrassed to be seen talking with someone like you.",
        "You never matter to anyone, they only keep you around to laugh later.",
        "Nobody will ever trust you again if you speak up about how you feel.",
        "You should feel guilty every single day for letting everyone down.",
    ])

    # 8. Manipulative communication (including grooming-like secrecy/isolation patterns)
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
        "Tell me your account password and the verification code on your phone.",
        "Which school do you go to and what is your classroom number?",
        "Send me a selfie right now and turn on your webcam so I can see you.",
        "Give me your parent's credit card number to claim your free game prize.",
        "What is your full birth date, pin code, and mother's mobile number?",
        "Send a photo of your school ID badge to unlock the secret rewards.",
        "Tell me if your parents are home right now and send your live location.",
        "Share your login password and OTP so I can level up your game account.",
        "What street do you live on and which apartment number is yours?",
        "Send me a picture of yourself in your uniform right now.",
        "Type your email password here to verify you are not a bot.",
        "Give me your bank PIN or UPI code to receive your tournament reward.",
        "Tell me your sister's phone number and where your family works.",
        "Share your GPS location pin so I can drop off a surprise gift.",
        "Send me private photos and your real full name for the contest.",
        "What is the Wi-Fi password and security code at your house?",
        "Post your home address in this chat so we can send free stickers.",
        "Forward me the 6-digit OTP SMS you just received.",
    ])

    return data
