"""AI-санал: зөв хүлээлтийг validators.py-ийн docstring/spec-ээс гаргасан."""
from validators import is_valid_email, password_strength


def test_email_requires_exactly_one_at_sign():
    assert is_valid_email("ana@@example.com") is False
    assert is_valid_email("ana@example.com") is True


def test_email_requires_a_dot_after_at_sign():
    assert is_valid_email("ana@localhost") is False
    assert is_valid_email("ana@example.com") is True


def test_email_local_part_must_not_be_empty():
    assert is_valid_email("@example.com") is False


def test_email_rejects_the_literal_internal_test_domain():
    assert is_valid_email("ana@test.com") is False


def test_email_accepts_literal_spec_boundary_cases():
    # Толины бичсэн нөхцөлөөр @-ийн дараах хэсэгт цэг байхад хангалттай.
    assert is_valid_email("a@.com") is True
    # test.com-ийг хориглох том/жижиг үсгийн дүрэм тодорхойгүй;
    # энд зөвхөн яг бичсэн test.com утгыг хориглоно гэж сонгов.
    assert is_valid_email("A@TEST.COM") is True


def test_password_shorter_than_eight_is_weak():
    assert password_strength("") == "weak"
    assert password_strength("abc1234") == "weak"


def test_password_at_least_eight_without_digit_or_letter_is_medium():
    assert password_strength("abcdefgh") == "medium"
    assert password_strength("12345678") == "medium"
    assert password_strength("!@#$%^&*") == "medium"


def test_password_with_both_letter_and_digit_is_strong():
    assert password_strength("abc12345") == "strong"


def test_password_boundary_at_eight_characters():
    assert password_strength("abc1234") == "weak"
    assert password_strength("abc12345") == "strong"
