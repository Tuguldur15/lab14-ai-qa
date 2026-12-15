from validators import is_valid_email, password_strength


def test_code_only_email_behavior():
    assert is_valid_email("a@b@c") is True
    assert is_valid_email("user@localhost") is True
    assert is_valid_email("@example.com") is True
    assert is_valid_email("user@test.com") is False


def test_code_only_password_behavior():
    assert password_strength("abc") == "weak"
    assert password_strength("abcdefghi") == "medium"
    assert password_strength("abc12345") == "strong"
