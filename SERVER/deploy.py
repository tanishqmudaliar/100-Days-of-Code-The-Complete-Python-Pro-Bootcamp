"""Signed, fast-forward-only deployment of this portfolio on PythonAnywhere."""

import hmac
import os
import re
import subprocess
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from flask import abort, jsonify, request

if __package__:
    from .config import GITHUB_REPOSITORY as REPOSITORY
else:
    from config import GITHUB_REPOSITORY as REPOSITORY

ROOT = Path("/home/100daysofcode/100-Days-of-Code-The-Complete-Python-Pro-Bootcamp")
WSGI = Path("/var/www/100daysofcode_pythonanywhere_com_wsgi.py")
STATE = ROOT.parent / ".portfolio-deploy"


class Refused(Exception):
    """Safe to include in the deployment response."""


def git(root, *args):
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, check=True,
        timeout=30, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    ).stdout.strip()


@contextmanager
def deployment_lock(directory):
    # Only PythonAnywhere (Linux) performs deployments. The OS releases the
    # lock even if the worker is interrupted during a reload.
    import fcntl

    with (directory / "deploy.lock").open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Refused("Deployment in progress") from None
        yield


def update(root, wsgi, target, running):
    if not wsgi.is_file() or not os.access(wsgi, os.W_OK):
        raise Refused("Check the WSGI path and permissions")
    if git(root, "rev-parse", "--abbrev-ref", "HEAD") != "main":
        raise Refused("Checkout must be on main")
    if git(root, "status", "--porcelain", "--untracked-files=normal"):
        raise Refused("Server checkout has local changes")
    git(root, "fetch", "--no-tags", "origin", "refs/heads/main")
    if git(root, "rev-parse", "FETCH_HEAD") != target:
        raise Refused("The tested commit is no longer the tip of main")
    if git(root, "rev-parse", "HEAD") != target:
        git(root, "merge-base", "--is-ancestor", "HEAD", target)
        git(root, "merge", "--ff-only", "--no-overwrite-ignore", target)
        if git(root, "rev-parse", "HEAD") != target:
            raise Refused("Unexpected revision after merge")
    elif running == target:
        return "already running"
    os.utime(wsgi, None)
    return "reload requested"


def register_deployment(app, root=ROOT, wsgi=WSGI, state=STATE):
    # Capture once at worker startup. Reading HEAD in /health could make an
    # old worker report success before it has actually reloaded.
    running = None
    if (state / "secret").is_file() and (root / ".git").exists():
        try:
            running = git(root, "rev-parse", "HEAD")
        except (OSError, subprocess.SubprocessError):
            app.logger.error("Cannot read deployment revision")

    @app.get("/health")
    def health():
        return jsonify(status="ok", revision=running), 200, {"Cache-Control": "no-store"}

    @app.post("/github-webhook")
    def webhook():
        if not running:
            abort(503)
        if not request.is_json or not request.content_length or request.content_length > 2048:
            abort(400)
        secret = (state / "secret").read_bytes().strip()
        if len(secret) < 32:
            abort(503)
        raw = request.get_data()
        expected = "sha256=" + hmac.digest(secret, raw, "sha256").hex()
        supplied = request.headers.get("X-Hub-Signature-256", "")
        if not hmac.compare_digest(expected.encode(), supplied.encode()):
            return jsonify(error="Invalid signature. Check WEBHOOK_SECRET against the server secret."), 403
        payload = request.get_json()
        if not isinstance(payload, dict):
            abort(400)
        target = payload.get("sha")
        stamp = payload.get("timestamp")
        if payload.get("repository") != REPOSITORY:
            return jsonify(error="Repository mismatch. Check GITHUB_REPOSITORY in SERVER/config.py."), 403
        if (payload.get("ref") != "refs/heads/main"
                or type(stamp) is not int or abs(time.time() - stamp) > 300
                or not isinstance(target, str) or not re.fullmatch("[0-9a-f]{40}", target)):
            return jsonify(error="Invalid deployment branch, timestamp or commit."), 403

        def log(result):
            with (state / "history.log").open("a", encoding="utf-8") as history:
                history.write(f"{datetime.now(timezone.utc).isoformat()} {target} {result}\n")

        try:
            with deployment_lock(state):
                log("started")
                result = update(root, wsgi, target, running)
                log(result)
        except Refused as error:
            log(str(error))
            return jsonify(error=str(error)), 409
        except (OSError, subprocess.SubprocessError) as error:
            log(type(error).__name__)
            app.logger.error("Deployment failed: %s", error)
            return jsonify(error="Check the PythonAnywhere error log"), 500
        return jsonify(status="ok", revision=target, result=result)
