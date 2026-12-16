"""Run a reviewed script in its own process and signal actual input boundaries."""
import builtins
import runpy
import sys
from pathlib import Path

PROMPT = "\x1eINPUT\x1e"


def read_answer(prompt=""):
    print(prompt, end=PROMPT + "\n", flush=True)
    line = sys.stdin.readline()
    if not line:
        raise SystemExit
    return line.rstrip("\n")


if __name__ == "__main__":
    script = Path(sys.argv[1])
    sys.path[0] = str(script.parent)
    sys.argv = [str(script)]
    builtins.input = read_answer
    try:
        runpy.run_path(str(script), run_name="__main__")
    except ValueError:
        print("That value could not be used. Run again and check the input format.")
    except ZeroDivisionError:
        print("Cannot divide by zero. Run again with a nonzero divisor.")
