import pytest
from validators import is_valid_email, password_strength


def test_valid_email_spec():
    assert is_valid_email("alice@example.com") is True
    assert is_valid_email("bob@sub.b.co") is True


def test_email_single_at_requirement():
    assert is_valid_email("no_at_symbol.com") is False
    assert is_valid_email("a@@example.com") is False
    assert is_valid_email("a@b@example.com") is False


def test_email_dot_after_at_requirement():
    assert is_valid_email("user@localhost") is False
    assert is_valid_email("user@nodotcom") is False
    assert is_valid_email("user@domain.co") is True


def test_email_non_empty_local_part():
    assert is_valid_email("@example.com") is False
    assert is_valid_email("@test.com") is False


def test_email_reject_test_com_domain():
    assert is_valid_email("user@test.com") is False
    assert is_valid_email("admin@test.com") is False


def test_password_strength():
    assert password_strength("1234567") == "weak"
    assert password_strength("abcdefgh") == "medium"
    assert password_strength("12345678") == "medium"
    assert password_strength("pass1234") == "strong"
