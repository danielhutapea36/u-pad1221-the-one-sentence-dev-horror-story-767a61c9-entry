"""The One-Sentence Dev Horror Story -- make.fun entry.

Writes exactly one horror story for developers (a single sentence of at
most 200 characters) to ``/output/entry.txt`` and then verifies what was
written, byte for byte.

The story names a real developer nightmare -- a production password
committed to a public repository -- and lands the scare in its final
words: by sunrise a stranger has already spent the cloud credit.

The program is deterministic: no randomness, no network, no clock, no
input files. It only ever writes the one fixed line below.

Gate (from competition.yaml / RULES.txt): ``/output/entry.txt`` must be
UTF-8 text of 1 to 200 characters, not only whitespace.
"""

import os
import sys
import unicodedata

# Gate bounds from the competition: 1 to 200 characters of text.
MIN_CHARS = 1
MAX_CHARS = 200

# Characters that end a sentence. The story must carry exactly one of
# them, and it must be the story's final character.
SENTENCE_TERMINATORS = ".!?"

# The entry: one sentence, 168 characters, one period, no filler.
# The nightmare is real (a production password in a public repo) and the
# scare lands last -- the stranger, the sunrise, the $40,000.
LINE = (
    "I pushed our production database password to a public repo at two "
    "in the morning, and by sunrise a stranger had already spent "
    "$40,000 of our cloud credit mining crypto."
)

OUTPUT_FILENAME = "entry.txt"


def _check_single_line(line):
    """Reject text that is empty, padded, or spans more than one line."""
    if not line:
        raise ValueError("story is empty")
    if line != line.strip():
        raise ValueError("story has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("story contains a line break")


def _check_no_control_chars(line):
    """Reject control characters (they are not part of a story)."""
    for char in line:
        if unicodedata.category(char) == "Cc":
            raise ValueError(
                "story contains a control character: U+%04X" % ord(char)
            )


def _check_length(line):
    """Enforce the gate: 1 to 200 characters, not only whitespace."""
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            "story is %d characters; the gate allows %d to %d"
            % (len(line), MIN_CHARS, MAX_CHARS)
        )
    if not line.strip():
        raise ValueError("story is only whitespace")


def _check_single_sentence(line):
    """Require exactly one sentence: one terminator, at the very end."""
    terminators = [c for c in line if c in SENTENCE_TERMINATORS]
    if len(terminators) != 1:
        raise ValueError(
            "story has %d sentence terminators; exactly one is required"
            % len(terminators)
        )
    if line[-1] not in SENTENCE_TERMINATORS:
        raise ValueError("story's single terminator is not its last character")


def validate(line):
    """Run every check and return the exact file text to write.

    The file holds the story followed by one trailing newline, exactly
    as the gate counts it.
    """
    _check_single_line(line)
    _check_no_control_chars(line)
    _check_length(line)
    _check_single_sentence(line)
    return line + "\n"


def resolve_output_dir():
    """Return the output directory: the env override, else /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def verify_written(written, expected):
    """Re-check the written file the way the sealed scorer sees it.

    Two checks, both on the bytes actually on disk: the file must be
    byte-identical to the validated text, and the text it carries (the
    trailing newline stripped, as the gate counts characters) must still
    pass the 1-200 character, non-whitespace gate. A write that silently
    changed the story fails here instead of reaching the judge.
    """
    if written != expected:
        raise RuntimeError("read-back mismatch: file differs from text")
    carried = written[:-1] if written.endswith("\n") else written
    if not MIN_CHARS <= len(carried) <= MAX_CHARS:
        raise RuntimeError(
            "written text is %d characters; the gate allows %d to %d"
            % (len(carried), MIN_CHARS, MAX_CHARS)
        )
    if not carried.strip():
        raise RuntimeError("written text is only whitespace")


def write_entry(text):
    """Write the validated text and read it back to prove the write."""
    output_dir = resolve_output_dir()
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, OUTPUT_FILENAME)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    verify_written(written, text)
    return path


def main():
    """Validate the story, write it, verify the file, report success."""
    text = validate(LINE)
    path = write_entry(text)
    print("wrote %s (%d characters)" % (path, len(LINE)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
