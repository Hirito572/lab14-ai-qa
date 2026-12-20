"""Өгөгдлийн дүрэм нь код учраас дүрмүүдээ өөрсдөө тестлэнэ."""
from pathlib import Path

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity, load,
)


def row(**kw):
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


UNITS = {"U01": "Компьютерийн ухааны тэнхим"}


def test_u1_exact_duplicate_is_found():
    assert [n for n, why in check_uniqueness(rows_of(row(), row())) if "U1" in why] == [3]


def test_u1_clean_rows_have_no_duplicates():
    assert check_uniqueness(rows_of(row(), row(staff_id="S10002"))) == []


def test_u2_reused_id_for_different_person_is_found():
    assert check_uniqueness(rows_of(row(), row(lastname="Цэцэг"))) == [(3, "U2 staff_id өөр овог/нэртэй хүнд давхар олгогдсон")]


def test_completeness_finds_missing_and_placeholder_required_values():
    found = check_completeness(rows_of(row(email=" "), row(education="мэдээлэл байхгvй")))
    assert found == [(2, "C1 email хоосон/орлуулагч утгатай"), (3, "C1 education хоосон/орлуулагч утгатай")]


def test_completeness_ignores_optional_empty_values():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


def test_c2_room_placeholder_is_found():
    found = check_completeness(rows_of(row(room="-")))
    assert found == [(2, "C2 room орлуулагч утгатай")]


def test_c2_ext_phone_placeholder_is_found():
    found = check_completeness(rows_of(row(ext_phone="0")))
    assert found == [(2, "C2 ext_phone орлуулагч утгатай")]



def test_c2_optional_empty_values_are_allowed():
    assert check_completeness(
        rows_of(row(room="", ext_phone=""))
    ) == []


def test_c2_whitespace_only_value_is_found():
    found = check_completeness(rows_of(row(room=" ")))
    assert found == [(2, "C2 room орлуулагч утгатай")]



def test_c2_latin_v_placeholder_is_recognized():
    found = check_completeness(
        rows_of(row(room="мэдээлэл байхгvй"))
    )
    assert found == [(2, "C2 room орлуулагч утгатай")]


def test_validity_finds_invalid_formats_and_future_hire_date():
    bad = row(staff_id="S1", email="bad", ext_phone="123", room="12", hire_date="2027-01-01", updated_at="2026/01/01")
    found = check_validity(rows_of(bad))
    assert len(found) == 6
    assert {why.split()[0] for _, why in found} == {"V1", "V2", "V3", "V4", "V5", "V6"}


def test_validity_accepts_boundary_formats():
    clean = row(room="321а", ext_phone="0000", hire_date="2026-09-01", updated_at="2024-09-01")
    assert check_validity(rows_of(clean)) == []


def test_consistency_finds_latin_lookalike_in_name():
    assert check_consistency(rows_of(row(lastname="Бat")))[0][0] == 2


def test_consistency_accepts_cyrillic_hyphenated_names_and_categories():
    assert check_consistency(rows_of(row(lastname="Бат-Эрдэнэ"))) == []


def test_accuracy_finds_reference_mismatch():
    assert check_accuracy(rows_of(row(unit_name="Буруу нэр")), UNITS)[0][0] == 2


def test_accuracy_accepts_exact_reference_pair():
    assert check_accuracy(rows_of(row()), UNITS) == []


def test_timeliness_flags_date_before_cutoff():
    assert check_timeliness(rows_of(row(updated_at="2024-08-31")))[0][0] == 2


def test_timeliness_accepts_exact_cutoff_boundary():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_k_anonymity_marks_singleton_combination():
    rows = rows_of(row(), row(staff_id="S10002", unit_id="U02", unit_name="Өөр"))
    assert k_anonymity(rows) == [2, 3]


def test_k_anonymity_does_not_mark_repeated_combination():
    rows = rows_of(row(), row(staff_id="S10002", lastname="Цэцэг", education="Магистр"))
    assert k_anonymity(rows) == []


def test_completeness_matches_staff_csv_rows_and_columns():
    rows = load(Path(__file__).with_name("staff.csv"))
    assert len(rows) == 296
    findings = check_completeness(rows)
    actual = [(n, *message.split()[:2]) for n, message in findings]
    expected = (
        [(n, "C1", "email") for n in (29, 56, 66, 69, 105, 141, 143, 160)]
        + [(n, "C2", "room") for n in (53, 91, 95, 152, 199, 219, 259)]
        + [(n, "C2", "ext_phone") for n in (85, 94, 233)]
    )
    assert sorted(actual) == sorted(expected)
    assert len({n for n, _, _ in actual}) == 18
