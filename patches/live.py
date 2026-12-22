"""Print a reviewable source diff for the Unity project. Never edit the input."""
import argparse
import difflib
from pathlib import Path
import re
import sys


def insert_once(source, pattern, lines):
    matches = list(re.finditer(pattern, source, re.MULTILINE))
    if len(matches) != 1:
        raise ValueError(f"Expected one match for {pattern!r}, found {len(matches)}")
    match = matches[0]
    indent = match["indent"] + "    "
    body = "\n".join(indent + line if line else "" for line in lines)
    tail = source[match.end():]
    if not tail.startswith("\n"):
        tail = "\n" + match["indent"] + tail.lstrip(" \t")
    return source[:match.end()] + "\n" + body + tail


def enter(source, signature, *lines):
    return insert_once(source, r"^(?P<indent>[ \t]*)(?:(?:private|internal|public|protected|virtual|override|sealed)\s+)*"
                       + signature + r"\s*\{", lines)


def presenter(source):
    # Distinct observable writes prevent identical-code folding even for
    # empty player stubs. Preserve the original callback bodies and ordering.
    source = insert_once(source, r"^(?P<indent>[ \t]*)[^\n/]*\bclass OutGameScenePresenter\b[^\n{]*\s*\{",
                         ["private volatile int liveTransitionPhase;"])
    for phase, name in enumerate(("OnNodeWillChange", "OnNodeDidChange", "OnDestroy"), 1):
        source = enter(source, rf"void\s+{name}\s*\(\s*\)",
                       f"liveTransitionPhase = {phase};")
    return source


def generate(root):
    name = "Assets/OutGameScenePresenter.cs"
    before = (root / name).read_bytes().decode("utf-8")
    if "liveTransitionPhase" in before:
        raise ValueError("Already patched: " + name)
    newline = "\r\n" if "\r\n" in before else "\n"
    after = presenter(before.replace("\r\n", "\n")).replace("\n", newline)
    return "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                        "a/" + name, "b/" + name))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        patch = generate(args.project.resolve())
    except (OSError, ValueError) as error:
        parser.error(str(error))
    sys.stdout.buffer.write(patch.encode("utf-8"))
