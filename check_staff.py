#!/usr/bin/env python3
"""Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах: python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md. Файлын толгой мөр = 1.
"""
import csv
import re
import sys
import unicodedata
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
STALE_BEFORE = date(2024, 9, 1)
REQUIRED = (
    "staff_id", "lastname", "firstname", "unit_id", "unit_name",
    "job_title", "education", "email", "hire_date", "updated_at",
)
JOB_TITLES = {
    "Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
    "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
    "Инженер", "Менежер",
}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+")


def load(path):
    """CSV-г [(файлын мөрийн дугаар, dict), ...] болгоно."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


def _is_missing(value):
    """Тольд заасан missing marker; ү/латин v-ийн гарын алдааг адилтгана."""
    normalized = (value or "").strip().casefold().translate(str.maketrans({"v": "ү"}))
    return normalized in {"", "-", "0", "мэдээлэл байхгүй"}


def _iso_date(value):
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    return parsed if parsed.isoformat() == value else None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    found = []
    seen_full = set()
    seen_ids = {}
    for n, r in rows:
        full_key = tuple(r.values())
        if full_key in seen_full:
            found.append((n, "U1 яг ижил мөр"))
        seen_full.add(full_key)
        staff_id = r.get("staff_id", "")
        identity = (r.get("lastname", ""), r.get("firstname", ""))
        if staff_id in seen_ids and seen_ids[staff_id] != identity:
            found.append((n, "U2 staff_id өөр овог/нэртэй хүнд давхар олгогдсон"))
        else:
            seen_ids.setdefault(staff_id, identity)
    return found

# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []

    for n, r in rows:
        # C1: Заавал бөглөх талбаруудыг шалгах
        for field in REQUIRED:
            if _is_missing(r.get(field, "")):
                found.append((n, f"C1 {field} хоосон/орлуулагч утгатай"))

        # C2: Нэмэлт талбаруудын placeholder утгыг шалгах
        # room болон ext_phone хоосон байж болно.
        for field in ("room", "ext_phone"):
            raw_value = r.get(field)

            if raw_value and _is_missing(raw_value):
                found.append((n, f"C2 {field} орлуулагч утгатай"))

    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    found = []
    for n, r in rows:
        value = r.get("staff_id", "")
        if not _is_missing(value) and not re.fullmatch(r"S\d{5}", value):
            found.append((n, "V1 staff_id нь S+5 орон биш"))

        value = r.get("email", "")
        if not _is_missing(value) and not EMAIL_RE.fullmatch(value):
            found.append((n, "V2 email нь нэг локал@домэйн.tld хаяг биш"))

        value = r.get("ext_phone", "")
        if not _is_missing(value) and not re.fullmatch(r"\d{4}", value):
            found.append((n, "V3 ext_phone нь яг 4 орон биш"))

        value = r.get("room", "")
        if not _is_missing(value) and not re.fullmatch(r"\d{3}[а-яё]??", value):
            found.append((n, "V4 room нь 3 орон + сонголтоор нэг кирилл жижиг үсэг биш"))

        value = r.get("hire_date", "")
        if not _is_missing(value):
            parsed = _iso_date(value)
            if parsed is None:
                found.append((n, "V5 hire_date YYYY-MM-DD биш"))
            elif parsed > AS_OF:
                found.append((n, "V5 hire_date хүчинтэй огнооноос хойш"))

        value = r.get("updated_at", "")
        if not _is_missing(value) and _iso_date(value) is None:
            found.append((n, "V6 updated_at YYYY-MM-DD биш"))
    return found


# ------------------------------------------------------------------ Consistency
def _is_cyrillic_name(value):
    if not value or value != value.strip() or "  " in value:
        return False
    if any(char.isspace() for char in value):
        return False
    for char in value:
        if char == "-":
            continue
        if unicodedata.category(char) not in {"Lu", "Ll"}:
            return False
        if "CYRILLIC" not in unicodedata.name(char, ""):
            return False
    return True


def check_consistency(rows):
    found = []
    for n, r in rows:
        name_values = [r.get("lastname", ""), r.get("firstname", "")]
        if any(not _is_missing(value) and not _is_cyrillic_name(value) for value in name_values):
            found.append((n, "S1 нэр кирилл үсэг/зураасны дүрэм эсвэл зайны дүрэм зөрчсөн"))
        if (not _is_missing(r.get("job_title", "")) and r["job_title"] not in JOB_TITLES) or (
            not _is_missing(r.get("education", "")) and r["education"] not in EDUCATION
        ):
            found.append((n, "S2 job_title/education хяналттай утгатай яг таарахгүй"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        unit_id = r.get("unit_id", "")
        if _is_missing(unit_id):
            continue  # Completeness хэмжүүрт орсон.
        if unit_id not in units or r.get("unit_name", "") != units[unit_id]:
            found.append((n, "A1 unit_id/unit_name units.csv лавлахтай таарахгүй"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, r in rows:
        value = r.get("updated_at", "")
        if _is_missing(value):
            continue
        parsed = _iso_date(value)
        if parsed is not None and parsed < STALE_BEFORE:
            found.append((n, "T1 updated_at 2024-09-01-ээс өмнө"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """(unit_id, job_title, education) ганц таарах k=1 мөрийн дугаар."""
    groups = Counter(tuple(r.get(field, "") for field in qi) for _, r in rows)
    return [n for n, r in rows if groups[tuple(r.get(field, "") for field in qi)] == 1]


DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        count = summary[dim]
        print(f"{dim:<14}{count:>15}{100 * (total - count) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
