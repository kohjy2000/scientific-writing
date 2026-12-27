"""Compare protected literals in UTF-8 text. Report locations without printing prose."""
import argparse
from pathlib import Path
import re

PATTERNS = {
    "numbers": re.compile(
        r"(?<!\w)(?:[<>≤≥]=?\s*)?[+−-]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)"
        r"(?:[eE][+−-]?\d+)?(?:\s*[%‰])?(?!\w)"),
    "equations": re.compile(
        r"\\begin\{(?P<env>equation\*?|align\*?|displaymath)\}.*?\\end\{(?P=env)\}"
        r"|\\\(.*?\\\)|\\\[.*?\\\]|(?<!\\)\$\$.*?(?<!\\)\$\$"
        r"|(?<!\\)\$(?!\$)(?:\\.|[^$\\])+(?<!\\)\$", re.S),
    "citations": re.compile(
        r"\\(?:[a-zA-Z]*cite[a-zA-Z]*|(?:auto|eq|c)?ref)\*?(?:\[[^\]]*\])*\{[^{}]+\}"
        r"|\[(?:\s*\d[\d \t,;–—-]*|[^\]\n]*@[\w:.-]+[^\]\n]*)\]"
        r"|\([^()\n]*\b(?:19|20)\d{2}[a-z]?\b[^()\n]*\)"),
    "figure/table references": re.compile(
        r"\b(?:(?:Supplementary|Extended Data)\s+)?(?:Fig(?:ure)?s?\.?|Tables?)\s+"
        r"[A-Z]?\d+[a-z]?\b(?:\s*(?:,|–|-|and\b)\s*(?:[A-Z]?\d+[a-z]?|[a-z])\b)*", re.I),
}


def compare(before, after, protected=()):
    left, right = (re.split(r"\n(?:[ \t]*\n)+", s.strip()) if s.strip() else []
                   for s in (before, after))
    if not left or not right:
        return ["Empty source or revision"]
    if len(left) != len(right):
        return [f"Paragraph count changed ({len(left)} to {len(right)})"]
    changes = []
    for index, (old, new) in enumerate(zip(left, right), 1):
        for name, pattern in PATTERNS.items():
            a, b = ([m.group() for m in pattern.finditer(t)] for t in (old, new))
            if a != b:
                changes.append(f"Paragraph {index} — {name}")
        for i, literal in enumerate(protected, 1):
            if old.count(literal) != new.count(literal):
                changes.append(f"Paragraph {index} — protected phrase {i}")
    for i, literal in enumerate(protected, 1):
        if not literal or literal not in before:
            changes.append(f"Protected phrase {i} missing from source")
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("revision", type=Path)
    parser.add_argument("--protect", action="append", default=[], metavar="PHRASE")
    args = parser.parse_args()
    try:
        changes = compare(args.original.read_text(encoding="utf-8"),
                          args.revision.read_text(encoding="utf-8"), args.protect)
    except (OSError, UnicodeError):
        parser.error("Cannot read both input files as UTF-8 text.")
    if changes:
        print("\n".join(changes))
        return 1
    print("No changes detected in the checked literals. Review meaning and attribution separately.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
