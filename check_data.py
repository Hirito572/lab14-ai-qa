#!/usr/bin/env python3
"""Validate a synthetic user CSV. Header is file line 1."""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_ROWS = 20
FIELDS = ("name", "email", "age", "country", "role")
EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")


def check(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != list(FIELDS):
            print(f"Толгой: {reader.fieldnames!r} — хүлээгдсэн багана таарахгүй")
            return 1
        rows = [(line, row) for line, row in enumerate(reader, start=2)]

    issues = 0
    if len(rows) != EXPECTED_ROWS:
        print(f"Мөрийн тоо: {len(rows)} — хүлээгдсэн {EXPECTED_ROWS}")
        issues += 1

    emails = defaultdict(list)
    for line, row in rows:
        for field in FIELDS:
            if not (row.get(field) or "").strip():
                print(f"Мөр {line}: {field} — хоосон талбар")
                issues += 1
        email = (row.get("email") or "").strip()
        if email and not EMAIL_RE.fullmatch(email):
            print(f"Мөр {line}: {email} — и-мэйлийн формат буруу")
            issues += 1
        if email:
            emails[email.casefold()].append(line)
        age_text = (row.get("age") or "").strip()
        if age_text:
            try:
                age = int(age_text)
            except ValueError:
                print(f"Мөр {line}: age={age_text} — бүхэл тоо биш")
                issues += 1
            else:
                if not 0 < age < 120:
                    print(f"Мөр {line}: age={age} — 0 < age < 120 мужаас гадуур")
                    issues += 1

    for email, lines in sorted(emails.items()):
        if len(lines) > 1:
            print(f"Мөр {', '.join(map(str, lines))}: {email} — и-мэйл давхардсан")
            issues += 1
    print(f"Нийт мөр: {len(rows)}; асуудал: {issues}")
    return 1 if issues else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py <csv-файл>")
    sys.exit(check(sys.argv[1]))
