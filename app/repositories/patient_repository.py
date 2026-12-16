from app.db.connection import db_cursor
from app.utils.arabic import normalize_arabic

FIELDS = (
    "full_name", "search_name", "phone", "phone2", "national_id", "gender",
    "birth_date", "address", "blood_type", "allergies", "chronic_diseases",
    "current_medications", "notes",
)

LIST_COLUMNS = (
    "id, full_name, phone, birth_date, gender, allergies, is_archived, created_at"
)


def _escape_like(text):
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _build_where(query, status):
    conditions, params = [], []
    if status == "active":
        conditions.append("is_archived = 0")
    elif status == "archived":
        conditions.append("is_archived = 1")

    # كل كلمة في البحث لازم تتحقق (AND): الأرقام بتدور في الموبايل/الرقم القومي/رقم الملف،
    # والكلمات بتدور في الاسم بعد توحيد الحروف.
    for token in normalize_arabic(query).split():
        if token.isdigit():
            parts = []
            if len(token) <= 9:
                parts.append("id = %s")
                params.append(int(token))
            if len(token) >= 3:
                parts += ["phone LIKE %s", "phone2 LIKE %s", "national_id LIKE %s"]
                params += [f"%{token}%"] * 3
            if parts:
                conditions.append("(" + " OR ".join(parts) + ")")
            else:
                conditions.append("1 = 0")
        else:
            conditions.append("search_name LIKE %s")
            params.append(f"%{_escape_like(token)}%")

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    return where, params


class PatientRepository:
    def insert(self, data):
        cols = ", ".join(FIELDS)
        marks = ", ".join(["%s"] * len(FIELDS))
        with db_cursor(commit=True) as cur:
            cur.execute(
                f"INSERT INTO patients ({cols}) VALUES ({marks})",
                [data.get(f) for f in FIELDS],
            )
            return cur.lastrowid

    def insert_many(self, rows, chunk_size=500):
        cols = ", ".join(FIELDS)
        marks = ", ".join(["%s"] * len(FIELDS))
        sql = f"INSERT INTO patients ({cols}) VALUES ({marks})"
        with db_cursor(commit=True) as cur:
            for i in range(0, len(rows), chunk_size):
                chunk = rows[i:i + chunk_size]
                cur.executemany(sql, [[r.get(f) for f in FIELDS] for r in chunk])

    def update(self, patient_id, data):
        sets = ", ".join(f"{f} = %s" for f in FIELDS)
        with db_cursor(commit=True) as cur:
            cur.execute(
                f"UPDATE patients SET {sets} WHERE id = %s",
                [data.get(f) for f in FIELDS] + [patient_id],
            )

    def get(self, patient_id):
        with db_cursor() as cur:
            cur.execute("SELECT * FROM patients WHERE id = %s", (patient_id,))
            return cur.fetchone()

    def set_archived(self, patient_id, archived):
        with db_cursor(commit=True) as cur:
            cur.execute(
                "UPDATE patients SET is_archived = %s WHERE id = %s",
                (1 if archived else 0, patient_id),
            )

    def search(self, query, status, limit, offset):
        where, params = _build_where(query, status)
        with db_cursor() as cur:
            cur.execute(f"SELECT COUNT(*) AS c FROM patients {where}", params)
            total = cur.fetchone()["c"]
            cur.execute(
                f"SELECT {LIST_COLUMNS} FROM patients {where} "
                "ORDER BY id DESC LIMIT %s OFFSET %s",
                params + [limit, offset],
            )
            return cur.fetchall(), total

    def find_by_phone(self, phone, exclude_id=None):
        sql = (
            "SELECT id, full_name, phone, is_archived FROM patients "
            "WHERE (phone = %s OR phone2 = %s)"
        )
        params = [phone, phone]
        if exclude_id:
            sql += " AND id <> %s"
            params.append(exclude_id)
        with db_cursor() as cur:
            cur.execute(sql + " ORDER BY id LIMIT 10", params)
            return cur.fetchall()

    def find_by_national_id(self, national_id, exclude_id=None):
        sql = "SELECT id, full_name, is_archived FROM patients WHERE national_id = %s"
        params = [national_id]
        if exclude_id:
            sql += " AND id <> %s"
            params.append(exclude_id)
        with db_cursor() as cur:
            cur.execute(sql + " LIMIT 1", params)
            return cur.fetchone()

    def stats(self):
        with db_cursor() as cur:
            cur.execute(
                "SELECT COALESCE(SUM(is_archived = 0), 0) AS active, "
                "COALESCE(SUM(is_archived = 1), 0) AS archived FROM patients"
            )
            row = cur.fetchone()
            return {"active": int(row["active"]), "archived": int(row["archived"])}