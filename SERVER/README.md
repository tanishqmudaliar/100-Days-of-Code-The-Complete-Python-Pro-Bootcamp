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

## PythonAnywhere setup

1. Upload/clone this repository.
2. Create a PythonAnywhere web app using Flask.
3. Set the working directory to the repository root and the WSGI file to:
   `SERVER/pythonanywhere_wsgi.py`.
4. Install dependencies in the web app virtualenv with `pip install -r requirements.txt`.

The WSGI file adds `SERVER` to `sys.path`, so the app works without moving any
project folders.

The project runner resolves the active virtualenv's Python binary instead of
using `sys.executable`. PythonAnywhere's WSGI process can expose uWSGI as
`sys.executable`; launching a project through that path causes an "unable to
load configuration" error. If a custom interpreter is required, set the
`PROJECT_PYTHON_EXECUTABLE` environment variable to its full path.
