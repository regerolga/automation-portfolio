#!/usr/bin/env python3
"""Look for secrets in skill files. Prints type and location, never the secret.

Usage: python3 guard.py <file or folder> [...]
Exit codes: 0 no known patterns, 1 findings, 2 nothing checked.
"""
import re
import sys
from pathlib import Path

RULES = {
    "IBAN": r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,3})?\b",
    "card number": r"(?<!\d)(?:\d{4}[ -]?){3}\d{4}(?!\d)",
    "API key": r"\b(?:sk-[\w-]{16,}|AIza[\w-]{30,}|gh[pousr]_\w{30,}|xox[abpr]-[\w-]{10,}|AKIA[0-9A-Z]{16})",
    "bot token": r"\b\d{8,10}:[\w-]{35}\b",
    "webhook": r"hook\.[\w.]*make\.com/\w{8,}|hooks\.slack\.com/services/[\w/]{20,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "password": r"(?i)\b(?:password|passwort|kennwort|passwd|\u043f\u0430\u0440\u043e\u043b\u044c)\b\s*[:=]\s*[`\"']?[^\s`\"',;)]{6,}",
    "tax number": r"(?i)(?:steuer-?id|idnr|steuernummer|tax id)\D{0,15}\d[\d /]{8,}\d",
}
SKIP = {".git", "node_modules", "__pycache__"}


def iban_ok(value):
    s = value.replace(" ", "")
    if not 15 <= len(s) <= 34:
        return False
    digits = "".join(str(int(c, 36)) for c in s[4:] + s[:4])
    return int(digits) % 97 == 1


def card_ok(value):
    total = 0
    for i, c in enumerate(reversed(re.sub(r"\D", "", value))):
        n = int(c) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


CHECKSUM = {"IBAN": iban_ok, "card number": card_ok}


def files(arg):
    p = Path(arg)
    if p.is_file():
        return [p]
    return [f for f in sorted(p.rglob("*")) if f.is_file() and not SKIP & set(f.parts)]


def main(args):
    checked = found = 0
    for arg in args:
        for f in files(arg):
            try:
                text = f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            checked += 1
            for label, rx in RULES.items():
                for m in re.finditer(rx, text):
                    value = m.group(0)
                    if label in CHECKSUM and not CHECKSUM[label](value):
                        continue
                    found += 1
                    line = text.count("\n", 0, m.start()) + 1
                    print(f"{f}:{line}: {label}: {value[:4]}… ({len(value)} chars)")
    if not checked:
        print("nothing checked: give an existing file or folder", file=sys.stderr)
        return 2
    print(f"{checked} files checked, {found} findings")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
