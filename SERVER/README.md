# Python project playground

From the repository root, run `python -m flask --app SERVER.app run` and visit
[the gallery](http://127.0.0.1:5000/). Run `python -m unittest SERVER.test_server`
to check routes, terminal replies, editor previews, Flashy and asset access.

## Current coverage

The gallery has 32 demos. Search by title or day and filter by type.

| Type | Folders | Browser behavior |
| --- | --- | --- |
| Console | Days 1-15 | Sixteen selected exercises, including two Day 3 projects. |
| Interactive | Day 18 | Six Canvas sketches with playback, scrubbing, extracted colors and PNG export. |
| Interactive | Days 19-23 | Four Canvas games with keyboard and touch controls. Days 20 and 21 share a single Snake game. |
| Interactive | Day 25 | A 28-state SVG quiz using the original map and CSV. Duplicate guesses, review and restart work in the browser. |
| Console | Day 16, Day 17, Day 26, Day 30 | Run the coffee machine, quiz and two NATO converters one prompt at a time. |
| Interactive | Day 27, Day 28, Day 29, Day 31 | Browser versions of the GUI starter, Pomodoro, password demo and Flashy. Use fictional credentials for Day 29. |
| Editor | Day 24, Day 32 | Preview mail merge and birthday letters in memory. Day 32 uses the first template and example names. It skips contacts, scheduling and email delivery. |

## Archive selection (phase 1)

`archive.py` registers exact script paths inside the nested course folder.
The first selected exercise for a day gets `/day-N`. Additional exercises use
a title suffix, such as `/day-3-python-pizza`. Keep the first entry stable.
To hide a selection, put its archive-relative path or day in `EXCLUDED_PROJECTS`.

| Days | Selected projects in order |
| --- | --- |
| 1-5 | Band name generator, Tip calculator, Treasure Island and Python Pizza, Rock paper scissors, Password generator |
| 6-10 | First function, Hangman, Caesar cipher, Blind auction, Calculator |
| 11-15 | Blackjack, Guess the number, Word count estimator, Higher or lower, Coffee machine basics |

Days 8 and 9 use the included solution scripts to handle decoding and bid
comparison correctly. Days 6 and 13 are short practice tasks. Other practice
steps, duplicates and the Day 16-100 placeholder stay outside the gallery.
Use Python 3.12 or newer for Day 14's f-string syntax. The console runner
signals each input call to the server and preserves the scripts on disk.

## Browser adaptations (phase 2)

`/day-18` groups the dotted line, square, polygons, random walk, dot painting
and spirograph under one selector. Several original file names differ from
the sketches they draw. Colorgram samples `Day 18/image.jpg` once per worker.
`/day-25` converts centered Turtle coordinates to SVG points using the supplied
478 by 561 map. Missed states appear without changing the CSV.

## Browser games (phase 3)

| Folder | Route | Controls and scoring |
| --- | --- | --- |
| Day 19 | /day-19 | Pick a color and start a race. Each of the six turtles takes random steps. |
| Day 20 & 21 | /day-20-21 | Use arrows, WASD or swipes. Each apple adds one segment. The browser remembers the high score when local storage is available. |
| Day 22 | /day-22 | Play with a friend on one device. Use W/S and the up/down arrows, or drag on each half of the court. First to seven wins. |
| Day 23 | /day-23 | Press Up or W, or tap the road. Move nine steps to advance and speed up traffic. |

The four adaptations share a Canvas renderer and controls in `static/arcade.js`.
Pause and resume with the play button. Restart begins a fresh game. Leaving
the window pauses play. The desktop Python scripts remain available locally.
Every top-level day folder through Day 32 now has a gallery entry.

## Discovery and deployment

`discovery.py` combines the archive registry with one project per top-level day folder.
Helper scripts and alternate exercises in included folders do not get separate
cards. Hidden directories (including .idea, .venv and .git) and SERVER are
infrastructure. `config.py` holds exclusions, GUI mappings and console guides.
Reload the worker after adding or changing folders because discovery is cached.

Review new scripts before deploying. Console programs run with the server's
permissions in their own project directories. Add scripts with file or network
side effects to EXCLUDED_PROJECTS until a suitable browser demo exists.
Only explicitly listed demo images are served by the project asset route.
Console and Flashy sessions live in worker memory and reset when it reloads.

## PythonAnywhere deployment

The [production site](https://100daysofcode.pythonanywhere.com/) uses Python 3.13.
The GitHub repository is `tanishqmudaliar/100-Days-of-Code-The-Complete-Python-Pro-Bootcamp`.
Use the canonical GitHub name in SERVER/config.py even if an older Git remote redirects to it.

### One-time setup

1. Publish these files to GitHub on `main`. The first workflow can test the code,
   but its deploy job will fail until this initial setup is complete. In a
   PythonAnywhere Bash console, check the existing checkout.

   ```bash
   cd /home/100daysofcode/100-Days-of-Code-The-Complete-Python-Pro-Bootcamp
   git status --short --branch
   git remote get-url origin
   ```

   Confirm the branch is `main`, origin points to the repository above and
   there are no local changes. Preserve any server edits before continuing.
   Check that Git can fetch without an interactive login. Activate the same
   Python 3.13 virtual environment used in the Web tab, then run

   ```bash
   git pull --ff-only origin main
   python -V
   python -m pip install -r requirements.txt
   python -c "from SERVER.app import app; print(app.test_client().get('/').status_code)"
   ```

   The last command should print 200. For future dependency changes, update
   this environment separately. The webhook only updates Git and reloads the app.

2. Generate the shared secret once, outside the checkout, from the same Bash console.

   ```bash
   (umask 077 && mkdir -p ~/.portfolio-deploy && python3.13 -c 'import pathlib, secrets; p = pathlib.Path.home() / ".portfolio-deploy/secret"; p.open("x").write(secrets.token_hex(32))')
   cat ~/.portfolio-deploy/secret
   ```

   Exclusive creation protects an existing key. Copy the value privately to
   [GitHub Actions secrets](https://github.com/tanishqmudaliar/100-Days-of-Code-The-Complete-Python-Pro-Bootcamp/settings/secrets/actions)
   as `WEBHOOK_SECRET` or set it in the `Production` environment. Use the same
   value on both sides. Keep it out of Git, logs, screenshots and chat.
   The public URL is fixed in `.github/deploy.py`. No PythonAnywhere API token
   or separate GitHub webhook registration is needed.

3. In [PythonAnywhere Web](https://www.pythonanywhere.com/user/100daysofcode/webapps/),
   keep the existing source and working directories. Back up
   `/var/www/100daysofcode_pythonanywhere_com_wsgi.py`. If the file already
   imports this checkout's Flask app, preserve that setup. Otherwise use
   [pythonanywhere_wsgi.py](pythonanywhere_wsgi.py) as the import snippet,
   keeping any existing environment initialization. The active WSGI file must
   be writable by the web app. Click **Reload** once to load the new routes.

4. Visit [health](https://100daysofcode.pythonanywhere.com/health). Confirm
   `revision` agrees with `git rev-parse HEAD` from the checkout. A null revision
   means the worker could not initialize deployment. Check the checkout,
   secret file and PythonAnywhere error log, then reload.
   Open [Actions](https://github.com/tanishqmudaliar/100-Days-of-Code-The-Complete-Python-Pro-Bootcamp/actions/workflows/deploy.yml)
   and choose **Run workflow** on `main` to verify the connection. An already
   running commit succeeds without a second reload.

### Ongoing operation

Pull requests to main run tests only. A push to main or a manual main run
tests the GitHub revision on Linux with Python 3.13. Once tests pass, Actions
sends a signed request to `/github-webhook`. The app checks the signature,
timestamp, repository and branch, locks the deployment and fetches origin/main.
It accepts only the tested tip, fast-forwards the checkout, then updates the
active WSGI file timestamp. Actions checks the new worker's startup revision
and the gallery. Reloads clear in-memory sessions.

Check GitHub Actions, `~/.portfolio-deploy/history.log` and the PythonAnywhere
error log if a deployment fails. A newer push can supersede an older run.
Resolve local changes or branch divergence manually. Never discard server
edits to force a deployment. To roll back a working deployment, revert the
problematic commit on main and push. If the app cannot start, update the
checkout manually to a tested fix and reload from the Web tab. A failed
health check does not roll back files automatically.

Run `python -m unittest SERVER.test_server SERVER.test_deploy -v` locally.
The deployment tests use temporary Git repositories and a Flask test client.
The file-lock test runs on Linux.

The project runner resolves the active virtualenv's Python binary instead of
using `sys.executable`. PythonAnywhere's WSGI process can expose uWSGI as
`sys.executable`; launching a project through that path causes an "unable to
load configuration" error. If a custom interpreter is required, set the
`PROJECT_PYTHON_EXECUTABLE` environment variable to its full path.
