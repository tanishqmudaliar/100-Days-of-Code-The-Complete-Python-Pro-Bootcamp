"""Bootstrap for /var/www/100daysofcode_pythonanywhere_com_wsgi.py."""

import sys

repo = "/home/100daysofcode/100-Days-of-Code-The-Complete-Python-Pro-Bootcamp"
if repo not in sys.path:
    sys.path.insert(0, repo)

from SERVER.app import app as application
