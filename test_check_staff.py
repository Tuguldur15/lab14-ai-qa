from check_staff import (
    check_accuracy,
    check_completeness,
    check_consistency,
    check_timeliness,
    check_uniqueness,
    check_validity,
    k_anonymity,
)

SAMPLE_UNITS = {
    "U01": "Компьютерийн ухааны тэнхим",
    "U02": "Программ хангамжийн тэнхим",
}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001",
        "lastname": "Бат",
        "firstname": "Болд",
        "unit_id": "U01",
        "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш",
        "education": "Магистр",
        "email": "bold.b@example.edu",
        "ext_phone": "1234",
        "room": "304",
        "hire_date": "2015-09-01",
        "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


# --- Uniqueness (U1, U2) ---
def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_same_staff_id_different_person_is_found():
    rows = rows_of(row(staff_id="S10001", lastname="Бат", firstname="Болд"), row(staff_id="S10001", lastname="Дорж", firstname="Тулга"))
    assert [n for n, _ in check_uniqueness(rows)] == [3]


# --- Completeness ---
def test_completeness_placeholder_found():
    rows = rows_of(row(email="-"))
    assert [n for n, _ in check_completeness(rows)] == [2]


def test_completeness_clean_row_passes():
    rows = rows_of(row())
    assert check_completeness(rows) == []


# --- Validity ---
def test_validity_bad_email_and_future_hire_date_found():
    rows = rows_of(row(email="invalid-email"), row(staff_id="S10002", hire_date="2026-10-01"))
    assert [n for n, _ in check_validity(rows)] == [2, 3]


def test_validity_clean_row_passes():
    rows = rows_of(row(room="321а", hire_date="2026-09-01"))
    assert check_validity(rows) == []


# --- Consistency ---
def test_consistency_latin_name_and_leading_space_found():
    rows = rows_of(row(firstname="Bold"), row(staff_id="S10002", lastname=" Бат"))
    assert [n for n, _ in check_consistency(rows)] == [2, 3]


def test_consistency_clean_row_passes():
    rows = rows_of(row(lastname="Цогт-Очир", education="Доктор"))
    assert check_consistency(rows) == []


# --- Accuracy ---
def test_accuracy_mismatched_unit_name_found():
    rows = rows_of(row(unit_id="U01", unit_name="Буруу нэр"))
    assert [n for n, _ in check_accuracy(rows, SAMPLE_UNITS)] == [2]


def test_accuracy_matching_unit_passes():
    rows = rows_of(row(unit_id="U01", unit_name="Компьютерийн ухааны тэнхим"))
    assert check_accuracy(rows, SAMPLE_UNITS) == []


# --- Timeliness ---
def test_timeliness_stale_updated_at_found():
    rows = rows_of(row(updated_at="2024-08-31"))
    assert [n for n, _ in check_timeliness(rows)] == [2]


def test_timeliness_boundary_2024_09_01_not_stale():
    rows = rows_of(row(updated_at="2024-09-01"))
    assert check_timeliness(rows) == []


# --- k-anonymity ---
def test_k_anonymity_unique_tuple():
    rows = rows_of(row(), row(staff_id="S10002", job_title="Профессор", education="Доктор"))
    assert k_anonymity(rows) == [2, 3]


def test_whitespace_only_room_is_incomplete():
    assert [n for n, _ in check_completeness(rows_of(row(room=" ")))] == [2]


def test_email_trailing_dot_is_invalid():
    assert [n for n, _ in check_validity(rows_of(row(email="a.b@example.edu.")))] == [2]


def test_education_trailing_space_is_inconsistent():
    assert [n for n, _ in check_consistency(rows_of(row(education="Магистр ")))] == [2]
