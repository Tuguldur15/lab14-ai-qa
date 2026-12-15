import csv
import re
import sys

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
EXPECTED_HEADER = ["name", "email", "age", "country", "role"]


def validate_csv(csv_path: str) -> list[str]:
    errors: list[str] = []
    seen_emails: dict[str, int] = {}

    with open(csv_path, mode="r", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))

    if not rows:
        return ["Мөр 1: Файл хоосон байна."]

    # Мөр 1 = толгой
    if rows[0] != EXPECTED_HEADER:
        errors.append(f"Мөр 1: Толгой буруу байна -> {rows[0]}")

    data_rows = rows[1:]
    if len(data_rows) != 20:
        errors.append(f"Мөрийн тоо: {len(data_rows)} өгөгдлийн мөр байна (20 байх ёстой).")

    for idx, row in enumerate(data_rows, start=2):
        if len(row) != 5:
            errors.append(f"Мөр {idx}: Баганын тоо {len(row)} байна (5 байх ёстой).")
            continue

        name, email, age_raw, country, role = [col.strip() for col in row]

        if not name:
            errors.append(f"Мөр {idx}: name талбар хоосон байна.")
        if not email:
            errors.append(f"Мөр {idx}: email талбар хоосон байна.")
        else:
            if not EMAIL_PATTERN.match(email):
                errors.append(f"Мөр {idx}: email='{email}' — формат буруу.")
            email_key = email.lower()
            if email_key in seen_emails:
                errors.append(f"Мөр {seen_emails[email_key]}, {idx}: {email} давхардсан.")
            else:
                seen_emails[email_key] = idx

        try:
            age_val = int(age_raw)
            if not (0 < age_val < 120):
                errors.append(f"Мөр {idx}: age={age_val} — мужаас гадуур (0 < age < 120).")
        except ValueError:
            errors.append(f"Мөр {idx}: age='{age_raw}' — бүхэл тоо биш эсвэл хоосон.")

        if not country:
            errors.append(f"Мөр {idx}: country талбар хоосон байна.")
        if not role:
            errors.append(f"Мөр {idx}: role талбар хоосон байна.")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Хэрэглээ: python3 check_data.py <file.csv>")
        return 1

    issues = validate_csv(sys.argv[1])
    if not issues:
        print("Бүх шалгалт амжилттай: асуудал олдсонгүй.")
        return 0

    for err in issues:
        print(err)
    return 1


if __name__ == "__main__":
    sys.exit(main())
