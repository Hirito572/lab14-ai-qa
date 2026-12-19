
#!/usr/bin/env python3
"""Check the quality of synthetic user data in a CSV file."""

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_ROWS = 20
EXPECTED_FIELDS = ["name", "email", "age", "country", "role"]

EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)


def check(path):
    issues = 0
    emails = defaultdict(list)

    try:
        with Path(path).open(
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as file:
            reader = csv.DictReader(file)

            if reader.fieldnames != EXPECTED_FIELDS:
                print("Алдаа: CSV баганын нэр эсвэл дараалал буруу.")
                print(f"Одоогийн баганууд: {reader.fieldnames}")
                print(f"Хүлээгдсэн баганууд: {EXPECTED_FIELDS}")
                return 1

            rows = list(reader)

    except FileNotFoundError:
        print(f"Алдаа: {path} файл олдсонгүй.")
        return 1
    except OSError as error:
        print(f"Файл уншихад алдаа гарлаа: {error}")
        return 1
    except csv.Error as error:
        print(f"CSV уншихад алдаа гарлаа: {error}")
        return 1

    # 1. Мөрийн тоог шалгах
    if len(rows) != EXPECTED_ROWS:
        print(
            f"Мөрийн тоо буруу: {len(rows)} "
            f"(хүлээгдсэн: {EXPECTED_ROWS})"
        )
        issues += 1

    # 2. Мөр бүрийн өгөгдлийг шалгах
    for line, row in enumerate(rows, start=2):

        # Хоосон талбар шалгах
        for field in EXPECTED_FIELDS:
            value = (row.get(field) or "").strip()

            if not value:
                print(f"Мөр {line}: {field} талбар хоосон байна.")
                issues += 1

        # Email формат болон давхардал шалгах
        email = (row.get("email") or "").strip()

        if email:
            if not EMAIL_PATTERN.fullmatch(email):
                print(f"Мөр {line}: Email формат буруу ({email}).")
                issues += 1

            emails[email.casefold()].append(line)

        # Насны утга шалгах
        age_text = (row.get("age") or "").strip()

        if age_text:
            try:
                age = int(age_text)
            except ValueError:
                print(
                    f"Мөр {line}: Нас бүхэл тоо биш ({age_text})."
                )
                issues += 1
            else:
                if not 0 < age < 120:
                    print(
                        f"Мөр {line}: Нас зөвшөөрөгдөх "
                        f"хязгаараас гадуур ({age})."
                    )
                    issues += 1

    # 3. Давхардсан email шалгах
    for email, lines in sorted(emails.items()):
        if len(lines) > 1:
            line_numbers = ", ".join(str(number) for number in lines)
            print(
                f"Мөр {line_numbers}: "
                f"{email} — email давхардсан."
            )
            issues += 1

    # 4. Эцсийн үр дүн
    print("--------------------------------")
    print(f"Нийт өгөгдлийн мөр: {len(rows)}")
    print(f"Илэрсэн асуудлын тоо: {issues}")

    if issues == 0:
        print("Үр дүн: PASS")
        return 0

    print("Үр дүн: FAIL")
    return 1


def main():
    if len(sys.argv) != 2:
        print(
            "Хэрэглээ: python3 check_data.py <csv-файл>",
            file=sys.stderr
        )
        return 2

    return check(sys.argv[1])


if __name__ == "__main__":
    sys.exit(main())
