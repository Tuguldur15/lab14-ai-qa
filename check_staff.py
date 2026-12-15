import csv
import datetime
import re
import sys

AS_OF_DATE = datetime.date(2026, 9, 1)
STALE_BEFORE_DATE = datetime.date(2024, 9, 1)

ALLOWED_JOB_TITLES = {
    "Профессор",
    "Дэд профессор",
    "Ахлах багш",
    "Багш",
    "Туслах багш",
    "Мэргэжилтэн",
    "Ахлах мэргэжилтэн",
    "Нягтлан бодогч",
    "Номын санч",
    "Инженер",
    "Менежер",
}
ALLOWED_EDUCATION = {"Бакалавр", "Магистр", "Доктор"}

STAFF_ID_RE = re.compile(r"^S\d{5}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\d{4}$")
ROOM_RE = re.compile(r"^\d{3}[а-яөүё]?$")
CYRILLIC_NAME_RE = re.compile(r"^[А-ЯӨҮЁа-яөүё-]+$")
LATIN_RE = re.compile(r"[A-Za-z]")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

PLACEHOLDER_EXACT = {"", "-", "0", "n/a", "na", "null", "none", "мэдээлэл байхгүй"}


def is_placeholder(val) -> bool:
    if val is None:
        return True
    s = str(val)
    if s == "" or s.strip() == "":
        return True
    low = s.strip().lower()
    if low in PLACEHOLDER_EXACT:
        return True
    if "байхг" in low or ("мэдээлэл" in low and "гүй" in low):
        return True
    return False


def parse_iso_date(val: str):
    if not isinstance(val, str) or not DATE_RE.match(val.strip()):
        return None
    try:
        return datetime.date.fromisoformat(val.strip())
    except ValueError:
        return None


def load(path):
    with open(path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return [(idx, row) for idx, row in enumerate(reader, start=2)]


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    found = []
    seen_full = set()
    first_staff_owner = {}

    for n, r in rows:
        full_key = tuple(r.values())
        if full_key in seen_full:
            found.append((n, "U1 яг ижил мөр"))
        else:
            seen_full.add(full_key)

        sid = (r.get("staff_id") or "").strip()
        person_key = ((r.get("lastname") or "").strip(), (r.get("firstname") or "").strip())
        if sid:
            if sid not in first_staff_owner:
                first_staff_owner[sid] = (n, person_key)
            else:
                orig_n, orig_person = first_staff_owner[sid]
                if person_key != orig_person:
                    found.append((n, f"U2 давхардсан staff_id={sid} (эхний мөр {orig_n})"))

    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    required_fields = [
        "staff_id", "lastname", "firstname", "unit_id", "unit_name",
        "job_title", "education", "email", "hire_date", "updated_at",
    ]
    optional_fields = ["ext_phone", "room"]

    for n, r in rows:
        for col in required_fields:
            if is_placeholder(r.get(col)):
                found.append((n, f"C1 заавал талбар {col} дутуу/орлуулагч утгатай"))
        for col in optional_fields:
            val = r.get(col)
            if val is not None and val.strip() != "" and is_placeholder(val):
                found.append((n, f"C2 нэмэлт талбар {col} орлуулагч утгатай ('{val.strip()}')"))

    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    found = []
    for n, r in rows:
        sid = (r.get("staff_id") or "").strip()
        if not is_placeholder(sid) and not STAFF_ID_RE.match(sid):
            found.append((n, f"V1 staff_id формат буруу ('{sid}')"))

        email = (r.get("email") or "").strip()
        if not is_placeholder(email):
            if any(sep in email for sep in [",", ";", " ", "/"]) or email.count("@") != 1 or not EMAIL_RE.match(email):
                found.append((n, f"V2 email формат буруу эсвэл олон хаягтай ('{email}')"))

        phone = (r.get("ext_phone") or "").strip()
        if not is_placeholder(phone) and not PHONE_RE.match(phone):
            found.append((n, f"V3 ext_phone формат буруу ('{phone}')"))

        room = (r.get("room") or "").strip()
        if not is_placeholder(room) and not ROOM_RE.match(room):
            found.append((n, f"V4 room формат буруу ('{room}')"))

        hire_raw = (r.get("hire_date") or "").strip()
        if not is_placeholder(hire_raw):
            hire_dt = parse_iso_date(hire_raw)
            if hire_dt is None:
                found.append((n, f"V5 hire_date огноо буруу ('{hire_raw}')"))
            elif hire_dt > AS_OF_DATE:
                found.append((n, f"V6 hire_date ({hire_raw}) as-of ({AS_OF_DATE}) огнооноос хойш"))

        upd_raw = (r.get("updated_at") or "").strip()
        if not is_placeholder(upd_raw) and parse_iso_date(upd_raw) is None:
            found.append((n, f"V7 updated_at огноо буруу ('{upd_raw}')"))

    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    found = []
    for n, r in rows:
        for field_code, col in [("K1", "lastname"), ("K2", "firstname")]:
            raw = r.get(col) or ""
            if is_placeholder(raw):
                continue
            if raw != raw.strip() or "  " in raw:
                found.append((n, f"{field_code} {col} илүү хоосон зайтай ('{raw}')"))
            elif LATIN_RE.search(raw) or not CYRILLIC_NAME_RE.match(raw.strip()):
                found.append((n, f"{field_code} {col} зөвхөн кирилл/- дүрэм зөрчсөн ('{raw.strip()}')"))

        title = (r.get("job_title") or "").strip()
        if not is_placeholder(title) and title not in ALLOWED_JOB_TITLES:
            found.append((n, f"K3 job_title жагсаалтаас гадуур ('{title}')"))

        edu = (r.get("education") or "").strip()
        if not is_placeholder(edu) and edu not in ALLOWED_EDUCATION:
            found.append((n, f"K4 education жагсаалтаас гадуур ('{edu}')"))

    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        uid = (r.get("unit_id") or "").strip()
        uname = (r.get("unit_name") or "").strip()
        if is_placeholder(uid) or is_placeholder(uname):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id='{uid}' units.csv лавлахад байхгүй"))
        elif uname != units[uid]:
            found.append((n, f"A2 unit_name='{uname}' нь {uid}-ийн лавлах нэр ('{units[uid]}')-тэй таарахгүй"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, r in rows:
        upd_raw = (r.get("updated_at") or "").strip()
        if is_placeholder(upd_raw):
            continue
        upd_dt = parse_iso_date(upd_raw)
        if upd_dt is not None and upd_dt < STALE_BEFORE_DATE:
            found.append((n, f"T1 updated_at={upd_raw} нь {STALE_BEFORE_DATE}-ээс өмнөх (хуучирсан)"))
    return found


# ------------------------------------------------------------------ k-anonymity
def k_anonymity(rows):
    counts = {}
    for _, r in rows:
        key = (
            (r.get("unit_id") or "").strip(),
            (r.get("job_title") or "").strip(),
            (r.get("education") or "").strip(),
        )
        counts[key] = counts.get(key, 0) + 1
    return [n for n, r in rows if counts[(
        (r.get("unit_id") or "").strip(),
        (r.get("job_title") or "").strip(),
        (r.get("education") or "").strip(),
    )] == 1]


DIMENSIONS = [
    ("Uniqueness", check_uniqueness),
    ("Completeness", check_completeness),
    ("Validity", check_validity),
    ("Consistency", check_consistency),
    ("Accuracy", check_accuracy),
    ("Timeliness", check_timeliness),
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
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
