"""Settings for the portfolio server.

Add a folder name to EXCLUDED_FOLDERS when it should not appear on the site.
Names are matched against top-level folders next to SERVER.
"""

EXCLUDED_FOLDERS = {
    "100 Days of Code - The Complete Python Pro Bootcamp",
}

# Projects that are too small, unfinished, or not ready to share can be
# listed here without deleting them from the repository.
EXCLUDED_PROJECTS = set()

RUN_TIMEOUT_SECONDS = 8
MAX_OUTPUT_CHARACTERS = 12_000
GITHUB_REPOSITORY = "tanishqmudaliar/100-Days-of-Code-The-Complete-Python-Pro-Bootcamp"
GITHUB_REPOSITORY_URL = f"https://github.com/{GITHUB_REPOSITORY}"

# The text here is shown to visitors before they run a project. Add a new
# entry when a newly discovered project needs custom instructions.
PROJECT_GUIDES = {
    "Day 16": {
        "title": "Coffee machine",
        "description": "Order coffee, inspect the machine report, and pay with virtual coins.",
        "instructions": (
            "Enter one response at a time. Start with espresso, latte, or "
            "cappuccino. For a drink, provide four whole-number coin counts "
            "in this order: quarters, dimes, nickles, pennies. Use report "
            "to inspect the machine or off to finish."
        ),
        "example_input": "latte\n10\n0\n0\n0\noff\n",
    },
    "Day 17": {
        "title": "True or false quiz",
        "description": "Answer the 12 general-knowledge questions and see your score.",
        "instructions": (
            "Enter True or False for the current question. The quiz prints the "
            "question before reading each answer and ends after question 12."
        ),
        "example_input": "True\nFalse\nTrue\nTrue\nTrue\nFalse\nTrue\nFalse\nTrue\nTrue\nFalse\nTrue\n",
    },
    "Day 24": {
        "title": "Mail merge",
        "description": "Creates a personalized letter for every name in the input file.",
        "instructions": (
            "Use [name] in your letter and enter one guest per line. "
            "Preview the personalized letters below."
        ),
        "example_input": "",
    },
    "Day 32": {
        "title": "Birthday letters",
        "description": "Personalize a birthday message and preview it with sample names.",
        "instructions": "Use [NAME] for each recipient. This preview never sends email or reads your contacts.",
    },
    "Day 26": {
        "title": "NATO phonetic alphabet",
        "description": "Converts a word into its NATO phonetic alphabet code words.",
        "instructions": (
            "Enter one word containing letters A-Z. The project prints the "
            "phonetic dictionary and then the code words for your input."
        ),
        "example_input": "hello\n",
    },
    "Day 30": {
        "title": "NATO phonetic alphabet (validated)",
        "description": "Converts a word into NATO code words and rejects non-letter input.",
        "instructions": (
            "Enter a word containing only letters A-Z. Invalid input is "
            "rejected and the project asks again until a valid word is entered."
        ),
        "example_input": "python\n",
    },
}

GUI_PROJECTS = {
    "Day 18": {
        "title": "Turtle drawing studio",
        "template": "gui/studio.html",
        "description": "Explore six drawings, from dashed lines to a 180-circle spirograph.",
    },
    "Day 19": {
        "title": "Turtle race",
        "template": "gui/arcade.html",
        "game": "race",
        "description": "Pick a turtle and cheer it on in a six-lane sprint.",
        "controls": "Choose your color before starting. Each race has a fresh set of random steps.",
    },
    "Day 20 & 21": {
        "title": "Snake orchard",
        "template": "gui/arcade.html",
        "game": "snake",
        "description": "Collect apples, grow longer and beat your personal best.",
        "controls": "Steer with arrows, WASD or a swipe. Avoid the edges and your tail.",
    },
    "Day 22": {
        "title": "Paddle rally",
        "template": "gui/arcade.html",
        "game": "rally",
        "description": "Challenge a friend to a two-player paddle match. First to seven wins.",
        "controls": "Left player uses W and S. Right player uses ↑ and ↓. On touchscreens, drag on your half.",
    },
    "Day 23": {
        "title": "Turtle crossing",
        "template": "gui/arcade.html",
        "game": "crossing",
        "description": "Find a gap in traffic and reach the far side as the cars speed up.",
        "controls": "Press ↑ or W, or tap the road to advance one lane. Wait for gaps between cars.",
    },
    "Day 25": {
        "title": "India states quiz",
        "template": "gui/states.html",
        "description": "Name all 28 states, locate them on the map and review the ones you missed.",
    },
    "Day 27": {
        "title": "My first GUI",
        "template": "gui/first_gui.html",
        "description": "Type into the entry field, click either button, and the label updates to match.",
    },
    "Day 28": {
        "title": "Pomodoro",
        "template": "gui/pomodoro.html",
        "description": "A real 25/5/20-minute Pomodoro timer that cycles work and break sessions automatically.",
    },
    "Day 29": {
        "title": "Password Manager",
        "template": "gui/password_manager.html",
        "description": "Generate and look up sample passwords in this tab. Use fictional details.",
    },
    "Day 31": {
        "title": "Flashy",
        "template": "gui/flashy.html",
        "description": "Language flashcards — flips to the English side after 3 seconds, or mark a word known/unknown.",
    },
}