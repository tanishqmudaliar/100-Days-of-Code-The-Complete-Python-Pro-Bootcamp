"""GitHub Actions client. Send only the signed deployment metadata."""

import hmac
import json
import os
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

SITE = "https://100daysofcode.pythonanywhere.com"


def live(sha):
    try:
        with urlopen(SITE + "/health", timeout=8) as response:
            health = json.load(response)
        if health.get("status") == "ok" and health.get("revision") == sha:
            with urlopen(SITE + "/", timeout=8) as response:
                return response.status == 200 and b"<main" in response.read()
    except (OSError, ValueError):
        pass
    return False


def main():
    secret = os.environ.get("WEBHOOK_SECRET", "").strip().encode()
    if len(secret) < 32:
        sys.exit("Configure WEBHOOK_SECRET in Production. See SERVER/README.md.")
    target = os.environ["GITHUB_SHA"]
    body = json.dumps({
        "repository": os.environ["GITHUB_REPOSITORY"],
        "ref": os.environ["GITHUB_REF"],
        "sha": target,
        "timestamp": int(time.time()),
    }).encode()
    request = Request(SITE + "/github-webhook", data=body, headers={
        "Content-Type": "application/json",
        "X-Hub-Signature-256": "sha256=" + hmac.digest(secret, body, "sha256").hex(),
    })
    try:
        with urlopen(request, timeout=90) as response:
            result = json.load(response)
        if result.get("status") != "ok" or result.get("revision") != target:
            sys.exit("Unexpected deployment response")
    except HTTPError as error:
        if error.code in (403, 409) and error.headers.get_content_type() == "application/json":
            sys.exit(f"HTTP {error.code}: {json.load(error)['error']}")
        sys.exit(f"Webhook returned HTTP {error.code}. Check SERVER/README.md and the server logs.")
    except OSError:
        # A reload can close the connection before the response arrives.
        print("Connection interrupted. Checking the running revision.")

    for _ in range(24):
        if live(target):
            print("Verified live portfolio at", target)
            return
        time.sleep(5)
    sys.exit("Could not verify the new worker. Check the PythonAnywhere error log.")


if __name__ == "__main__":
    main()
