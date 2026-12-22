"""Print a reviewable source diff for the Unity project. Never edit the input."""
import argparse
import difflib
from pathlib import Path
import re
import sys


def insert_once(source, pattern, lines, extra="    "):
    matches = list(re.finditer(pattern, source, re.MULTILINE))
    if len(matches) != 1:
        raise ValueError(f"Expected one match for {pattern!r}, found {len(matches)}")
    match = matches[0]
    indent = match["indent"] + extra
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


GATE = "global::UnityEngine.Rendering.Universal.LiveFreeCameraDof"


def director(source):
    # Mark only a view actually applied by the director, never a requested mode.
    begin = re.search(r"\bvoid\s+Begin\s*\([^()]*\brenderingCamera\s*\)\s*\{", source)
    marker = r"^(?P<indent>[ \t]*)(?:this\.)?viewApplied\s*=\s*true;[ \t]*(?://[^\n]*)?$"
    match = re.search(marker, source, re.MULTILINE)
    mark = match.start() if match else -1
    if not begin or mark < begin.end() or re.search(r"\bvoid\s+\w+\s*\(", source[begin.end():mark]):
        raise ValueError("Review DirectorCamera.Begin manually: viewApplied marker missing")
    source = insert_once(source, marker,
                         ['if (viewApplied && mode == "free" && renderingCamera == camera)',
                          f"    {GATE}.Begin(renderingCamera);"], extra="")
    source = enter(source, r"void\s+End\s*\([^()]*\brenderingCamera\s*\)",
                   f"{GATE}.End(renderingCamera);")
    for name in ("Restore", "ReleaseView", "Dispose"):
        source = enter(source, rf"void\s+{name}\s*\(\s*\)", f"{GATE}.End(camera);")
    return source


def render(source):
    return enter(source, r"bool\s+DoVLDOF\s*\([^()]*\bcameraData\s*\)",
                 f"if ({GATE}.Skip(cameraData.camera)) return false;")


def generate(root, urp):
    runtime = urp / "Runtime"
    gate = runtime / "LiveFreeCameraDof.cs"
    if gate.exists():
        raise ValueError(f"{gate} already exists")
    for path, transform in (
        (root / "Assets/OutGameScenePresenter.cs", presenter),
        (root / "Assets/TrueEndHost/DirectorCamera.cs", director),
        (runtime / "QualiArts/VL/Rendering/Internal/VLPostProcessPass.cs", render),
        (gate, None),
    ):
        name = path.relative_to(root).as_posix()
        before = path.read_text(encoding="utf-8") if transform else ""
        if GATE in before or "liveTransitionPhase" in before:
            raise ValueError(f"Already patched: {name}")
        after = transform(before) if transform else Path(__file__).with_name(gate.name).read_text(encoding="utf-8")
        yield from difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                       "a/" + name if transform else "/dev/null", "b/" + name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("embedded_urp", type=Path, help="URP package inside the project")
    args = parser.parse_args()
    try:
        patch = "".join(generate(args.project.resolve(), args.embedded_urp.resolve()))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    sys.stdout.buffer.write(patch.encode("utf-8"))
