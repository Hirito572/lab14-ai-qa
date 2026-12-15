"""Код-only туршилт: ажиглагдсан одоогийн зан үйлийг шалгах жишээ."""
from validators import is_valid_email, password_strength


def test_code_accepts_strings_with_at_unless_the_exact_test_domain_suffix():
    assert is_valid_email("anything@anything") is True
    assert is_valid_email("a@@b.com") is True
    assert is_valid_email("@example.com") is True
    assert is_valid_email("a@test.com") is False


def test_code_password_classification():
    assert password_strength("short") == "weak"
    assert password_strength("abcdefgh") == "medium"
    assert password_strength("12345678") == "medium"
    assert password_strength("abc12345") == "strong"
