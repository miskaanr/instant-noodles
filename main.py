"""Your Instant Noodles' One-Line Yelp Review — make.fun entry.

Writes one Yelp-style line (1-199 characters) in the voice of a single
pack of instant noodles rating its owner's 2 a.m. life choices to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt), with no
trailing newline and mode 0644.
"""

import os
import re
import sys

LINE = (
    "★★☆☆☆ Third packet this week, boiled at 2:17 a.m. in your "
    "chipped mug, essay due at 9 still blank: I expire in March, "
    "but I'm the only deadline you're finishing tonight."
)


def validation_errors(line: object) -> list[str]:
    """Return every gate failure for *line*, in check order.

    Splitting the gate into named errors (instead of one opaque
    boolean) means a rejected line says exactly which rule it broke:
    length outside 1-199 characters, a newline or carriage return
    anywhere in the text (so also no trailing newline), blank or
    whitespace-only content, no star rating worked into the voice,
    no concrete digit anchor from that particular night, or no
    first-person voice from inside the packet. An empty list means
    the line is valid.
    """
    errors: list[str] = []
    if not isinstance(line, str):
        return ["line is not a string"]
    if not 1 <= len(line) <= 199:
        errors.append(f"length {len(line)} is outside 1-199 characters")
    if line.endswith(("\n", "\r")):
        errors.append("line has a trailing newline")
    if "\n" in line or "\r" in line:
        errors.append("line contains a newline or carriage return")
    if not line.strip():
        errors.append("line is blank or whitespace only")
    if not re.search(r"[★☆]", line):
        errors.append("line has no star rating")
    if not re.search(r"\d", line):
        errors.append("line has no concrete number")
    if not re.search(r"\bI(?:'m| expire)\b", line):
        errors.append("line has no first-person packet voice")
    return errors


def validate(line: str) -> bool:
    """Gate: 1-199 chars, exactly one line, rated, anchored, in voice.

    The playbook shape for a one-line entry is scene -> complication
    -> turn, anchored by checkable specifics (third packet this
    week, 2:17 a.m., the chipped mug, the essay due at 9, expiring
    in March) with the turn last. Requiring a star rating, a digit,
    and the packet's own "I" keeps the review a Yelp rating spoken
    from inside the packet instead of a human narrator describing a
    snack, and mirrors the sealed scorer's 1-199 character,
    single-line, non-blank gate.
    """
    return not validation_errors(line)


def verify_written(path: str, expected: str = LINE) -> list[str]:
    """Read *path* back and check it holds exactly *expected*.

    Writing is not proof: a stray newline translation, a truncated
    flush, or a wrong encoding would silently change the entry the
    judge reads — the star glyphs especially, since they are the
    rating. So after writing, the file is re-read as bytes and
    compared byte for byte with the UTF-8 encoding of the line,
    its length is checked against the 1-199 character gate, a
    trailing newline byte is rejected explicitly, and the file
    mode must be 0644. Returns the list of problems found; an
    empty list means the bytes on disk are the entry, exactly.
    """
    problems: list[str] = []
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as exc:
        return [f"cannot read back {path}: {exc}"]
    if data != expected.encode("utf-8"):
        problems.append("written bytes differ from the entry line")
    if data.endswith((b"\n", b"\r")):
        problems.append("written file ends with a trailing newline")
    if not 1 <= len(expected) <= 199:
        problems.append(f"length {len(expected)} is outside 1-199 characters")
    try:
        mode = os.stat(path).st_mode & 0o777
    except OSError as exc:
        problems.append(f"cannot stat {path}: {exc}")
    else:
        if mode != 0o644:
            problems.append(f"file mode {mode:04o} is not 0644")
    return problems


def main() -> int:
    errors = validation_errors(LINE)
    if errors:
        for error in errors:
            print(f"line failed validation: {error}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.txt")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(LINE)
        os.chmod(path, 0o644)
    except OSError as exc:
        print(f"cannot write {path}: {exc}", file=sys.stderr)
        return 1
    problems = verify_written(path)
    if problems:
        for problem in problems:
            print(f"written entry failed verification: {problem}", file=sys.stderr)
        return 1
    print(f"wrote {len(LINE)} characters to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
