"""Exercise the deployment boundary without accessing GitHub or PythonAnywhere."""
import contextlib
import hmac
import io
import json
import runpy
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from flask import Flask

from SERVER import deploy

SECRET = b"unit-test-only-" * 4


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        directory = Path(temporary.name)
        self.origin = directory / "origin"
        self.root = directory / "checkout"
        self.state = directory / "state"
        self.wsgi = directory / "wsgi.py"
        self.wsgi.write_text("# preserved", encoding="utf8")
        os.utime(self.wsgi, (1000000000, 1000000000))
        self.state.mkdir()
        (self.state / "secret").write_bytes(SECRET + b"\n")
        deploy.git(directory, "init", "-b", "main", "origin")
        self.start = self.commit("one")
        deploy.git(directory, "clone", "--no-hardlinks", "origin", "checkout")
        self.target = self.commit("two")
        self.client = self.worker()
        if sys.platform == "win32":
            # fcntl is available on the Actions runner and PythonAnywhere.
            lock = patch.object(deploy, "deployment_lock", return_value=contextlib.nullcontext())
            lock.start()
            self.addCleanup(lock.stop)

    def worker(self):
        app = Flask(__name__)
        app.testing = True
        deploy.register_deployment(app, self.root, self.wsgi, self.state)
        return app.test_client()

    def commit(self, value):
        (self.origin / "demo.txt").write_text(value, encoding="utf8")
        deploy.git(self.origin, "add", "demo.txt")
        deploy.git(self.origin, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                   "commit", "--no-gpg-sign", "-m", value)
        return deploy.git(self.origin, "rev-parse", "HEAD")

    def post(self, key=SECRET, **changes):
        data = dict(repository=deploy.REPOSITORY, ref="refs/heads/main",
                    sha=self.target, timestamp=int(time.time()))
        data.update(changes)
        body = json.dumps(data).encode()
        signature = hmac.digest(key, body, "sha256").hex()
        return self.client.post("/github-webhook", data=body, content_type="application/json",
                                headers={"X-Hub-Signature-256": "sha256=" + signature})

    def test_verified_update_and_worker_reload(self):
        self.assertEqual(self.post().status_code, 200)
        self.assertEqual(deploy.git(self.root, "rev-parse", "HEAD"), self.target)
        self.assertGreater(self.wsgi.stat().st_mtime, 1000000000)
        self.assertEqual(self.wsgi.read_text(), "# preserved")
        self.assertEqual(self.client.get("/health").json["revision"], self.start)
        self.client = self.worker()
        self.assertEqual(self.client.get("/health").json["revision"], self.target)
        self.assertEqual(self.post().json["result"], "already running")
        self.assertIn(self.target, (self.state / "history.log").read_text())

    def test_actions_client_against_webhook(self):
        client = runpy.run_path(str(Path(__file__).parents[1] / ".github" / "deploy.py"))
        paths = []

        def local_request(request, timeout):
            if isinstance(request, str):
                path = request.removeprefix(client["SITE"])
                paths.append(path)
                if path == "/health":
                    response = self.worker().get(path)
                    return io.BytesIO(response.data)
                self.assertEqual(path, "/")
                page = io.BytesIO(b"<main>Portfolio</main>")
                page.status = 200
                return page
            path = request.full_url.removeprefix(client["SITE"])
            paths.append(path)
            response = self.client.post(path, data=request.data, headers=dict(request.header_items()))
            self.assertEqual(response.status_code, 200)
            return io.BytesIO(response.data)

        # Use the actual Actions repository identity, independent of the server's allowlist.
        repository = os.getenv("GITHUB_REPOSITORY", "tanishqmudaliar/100-Days-of-Code-The-Complete-Python-Pro-Bootcamp")
        with patch.dict(os.environ, WEBHOOK_SECRET=SECRET.decode(), GITHUB_SHA=self.target,
                        GITHUB_REPOSITORY=repository, GITHUB_REF="refs/heads/main"):
            with patch.dict(client["main"].__globals__, urlopen=local_request):
                client["main"]()
        self.assertEqual(paths, ["/github-webhook", "/health", "/"])

    def test_rejected_payloads(self):
        for change in [{"key": b"wrong"}, {"ref": "refs/heads/dev"}, {"repository": "other"},
                       {"timestamp": 1}, {"sha": "HEAD"}]:
            self.assertEqual(self.post(**change).status_code, 403)
        self.assertEqual(self.post(sha=self.start).status_code, 409)
        self.assertEqual(deploy.git(self.root, "rev-parse", "HEAD"), self.start)
        self.assertEqual(self.wsgi.stat().st_mtime, 1000000000)

    def test_preserve_changes(self):
        local = self.root / "demo.txt"
        local.write_text("unsaved work", encoding="utf8")
        self.assertEqual(self.post().status_code, 409)
        self.assertEqual(local.read_text(), "unsaved work")

    @unittest.skipIf(sys.platform == "win32", "PythonAnywhere uses Linux file locks")
    def test_concurrent_deploy(self):
        with deploy.deployment_lock(self.state):
            self.assertEqual(self.post().status_code, 409)
