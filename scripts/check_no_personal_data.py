#!/usr/bin/env python3
"""Pre-commit hook: fail if a tracked text file contains what looks like a real
Indian vehicle registration number or a 10-digit Indian mobile number.
Synthetic values used in docs/tests are whitelisted below."""

import re
import sys

REG = re.compile(r"\b[A-Z]{2}[ -]?\d{1,2}[ -]?[A-Z]{1,3}[ -]?\d{4}\b")
PHONE = re.compile(r"(?<!\d)[6-9]\d{9}(?!\d)")
WHITELIST = {"HR01AB1234", "DL01AB1234", "9999999999"}

bad = 0
for path in sys.argv[1:]:
    try:
        text = open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        continue
    for m in list(REG.finditer(text)) + list(PHONE.finditer(text)):
        tok = m.group(0).replace(" ", "").replace("-", "")
        if tok in WHITELIST:
            continue
        print(f"{path}: possible personal data: {m.group(0)}")
        bad += 1
sys.exit(1 if bad else 0)
