"""Flask application for the Python project portfolio."""

from __future__ import annotations

import csv
import random
from functools import lru_cache
import uuid
from urllib.parse import quote

from flask import Flask, abort, jsonify, render_template, request, send_from_directory

try:
    from .config import GITHUB_REPOSITORY_URL
    from .discovery import REPOSITORY_DIR, discover_projects, get_project
    from .sessions import ProjectSession
    from .deploy import register_deployment
except ImportError:
    from config import GITHUB_REPOSITORY_URL
    from discovery import REPOSITORY_DIR, discover_projects, get_project
    from sessions import ProjectSession
    from deploy import register_deployment

app = Flask(__name__)
register_deployment(app)
SESSIONS: dict[str, ProjectSession] = {}
GUI_STATE: dict[str, dict] = {}


def load_flashy_deck(project):
    import pandas
    try:
        data = pandas.read_csv(project.path / "data" / "words_to_learn.csv")
    except FileNotFoundError:
        fr = pandas.read_csv(project.path / "data" / "french_words.csv").rename(columns={"French": "Word"})
        fr["Language"] = "French"
        hi = pandas.read_csv(project.path / "data" / "hindi_words.csv").rename(columns={"Hindi": "Word"})
        hi["Language"] = "Hindi"
        data = pandas.concat([fr, hi], ignore_index=True)
    return data.to_dict(orient="records")


def get_flashy_state(project, session_id):
    if session_id not in GUI_STATE:
        GUI_STATE[session_id] = {"deck": load_flashy_deck(project)}
    return GUI_STATE[session_id]


@lru_cache(maxsize=1)
def drawing_palette(image):
    import colorgram
    return ["#%02x%02x%02x" % tuple(color.rgb) for color in colorgram.extract(str(image), 30)]


def render_gui_project(project):
    guide = project.guide or {}
    if project.name in {"Day 18", "Day 25"}:
        if project.name == "Day 18":
            context = {"palette": drawing_palette(project.path / "image.jpg")}
        else:
            with (project.path / "28_states.csv").open(encoding="utf-8", newline="") as file:
                context = {"states": list(csv.DictReader(file))}
        return render_template(guide["template"], title=guide["title"], project=project,
                               github_url=github_folder_url(project), **context)
    if project.name == "Day 31":
        session_id = request.args.get("session_id") or str(uuid.uuid4())
        state = get_flashy_state(project, session_id)
        card = random.choice(state["deck"])
        state["current"] = card
        return render_template(guide["template"], title=guide.get("title", project.name),
                               project=project, card=card, session_id=session_id)
    return render_template(guide["template"], title=guide.get("title", project.name),
                           project=project, github_url=github_folder_url(project))


def github_folder_url(project) -> str:
    path = project.path.relative_to(REPOSITORY_DIR).as_posix()
    return f"{GITHUB_REPOSITORY_URL}/tree/main/{quote(path)}"


def render_mail_merge(project):
    guide = project.guide or {}
    birthday = project.name == "Day 32"
    token = "[NAME]" if birthday else "[name]"
    if birthday:
        letter = (project.path / "letter_templates" / "letter_1.txt").read_text(encoding="utf-8")
        names = "Alex\nSam"
    else:
        letter = (project.path / "Input/Letters/starting_letter.txt").read_text(encoding="utf-8")
        names = (project.path / "Input/Names/invited_names.txt").read_text(encoding="utf-8")
    letters = []
    error = None
    if request.method == "POST":
        letter = request.form.get("starting_letter", "")
        names = request.form.get("invited_names", "")
        guests = [line.strip() for line in names.splitlines() if line.strip()]
        if len(letter) > 10000 or len(names) > 5000 or len(guests) > 100:
            error = "Use up to 100 names, 5,000 guest list characters and 10,000 letter characters."
        elif not guests or not letter.strip():
            error = "Enter a letter and at least one name."
        else:
            letters = [(name, letter.replace(token, name)) for name in guests]
    return render_template(
        "mail_merge.html", title=guide.get("title", project.name), project=project, guide=guide,
        github_url=github_folder_url(project), letter=letter, names=names, letters=letters, error=error,
    )


@app.get("/")
def index():
    return render_template("index.html", title="Python playground | 100 Days of Code", repository=GITHUB_REPOSITORY_URL,
                           projects=[project for project in discover_projects() if project.runnable])


@app.route("/<slug>", methods=["GET", "POST"])
def project_page(slug: str):
    project = get_project(slug)
    if project is None or not project.runnable:
        abort(404)
    if project.kind == "gui":
        return render_gui_project(project)
    if project.kind == "editor":
        return render_mail_merge(project)
    session_id = request.form.get("session_id") or request.args.get("session_id") or str(uuid.uuid4())
    session = SESSIONS.get(session_id)
    if session is None or session.project.slug != project.slug:
        session = ProjectSession(project)
        SESSIONS[session_id] = session
    output, waiting = session.advance(request.form.get("input", "") if request.method == "POST" else "")
    if not waiting:
        SESSIONS.pop(session_id, None)
    return render_template(
        "project.html", title=(project.guide or {}).get("title", project.name), project=project, guide=project.guide or {},
        github_url=github_folder_url(project), output=output, waiting=waiting, session_id=session_id,
    )

@app.post("/<slug>/next")
def gui_next(slug: str):
    project = get_project(slug)
    if project is None or project.name != "Day 31":
        abort(404)
    payload = request.get_json(force=True)
    session_id = payload.get("session_id") or str(uuid.uuid4())
    state = get_flashy_state(project, session_id)
    card = random.choice(state["deck"])
    state["current"] = card
    return jsonify(session_id=session_id, card=card)


@app.post("/<slug>/known")
def gui_known(slug: str):
    project = get_project(slug)
    if project is None or project.name != "Day 31":
        abort(404)
    payload = request.get_json(force=True)
    session_id = payload.get("session_id") or str(uuid.uuid4())
    state = get_flashy_state(project, session_id)
    current = state.get("current")
    if current in state["deck"]:
        state["deck"].remove(current)
    if not state["deck"]:
        state["deck"] = load_flashy_deck(project)
    card = random.choice(state["deck"])
    state["current"] = card
    return jsonify(session_id=session_id, card=card)


@app.get("/<slug>/assets/<path:filename>")
def project_asset(slug: str, filename: str):
    project = get_project(slug)
    assets = {
        "Day 25": {"blank_states_img.gif"},
        "Day 28": {"tomato.png"},
        "Day 29": {"logo.png"},
        "Day 31": {"images/card_front.png", "images/card_back.png", "images/right.png", "images/wrong.png"},
    }
    if project is None or filename not in assets.get(project.name, set()):
        abort(404)
    return send_from_directory(project.path, filename)


if __name__ == "__main__":
    app.run(debug=True)
