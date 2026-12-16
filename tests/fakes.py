"""مخزن مرضى في الذاكرة بنفس واجهة PatientRepository، لاختبار الـ service من غير MySQL."""
from datetime import datetime

from app.repositories.patient_repository import FIELDS
from app.utils.arabic import normalize_arabic


class FakeRepo:
    def __init__(self):
        self.rows = {}
        self.next_id = 1

    def insert(self, data):
        pid = self.next_id
        self.next_id += 1
        row = {f: data.get(f) for f in FIELDS}
        row.update(id=pid, is_archived=0, created_at=datetime.now(), updated_at=datetime.now())
        self.rows[pid] = row
        return pid

    def update(self, pid, data):
        self.rows[pid].update({f: data.get(f) for f in FIELDS})

    def get(self, pid):
        row = self.rows.get(pid)
        return dict(row) if row else None

    def set_archived(self, pid, archived):
        self.rows[pid]["is_archived"] = 1 if archived else 0

    def search(self, query, status, limit, offset):
        words = normalize_arabic(query).split()
        out = []
        for r in sorted(self.rows.values(), key=lambda r: -r["id"]):
            if status == "active" and r["is_archived"]:
                continue
            if status == "archived" and not r["is_archived"]:
                continue
            ok = True
            for w in words:
                if w.isdigit():
                    ok &= (str(r["id"]) == w) or w in (r["phone"] or "")
                else:
                    ok &= w in r["search_name"]
            if ok:
                out.append(dict(r))
        return out[offset:offset + limit], len(out)

    def find_by_phone(self, phone, exclude_id=None):
        return [
            dict(r) for r in self.rows.values()
            if phone in (r["phone"], r["phone2"]) and r["id"] != exclude_id
        ]

    def find_by_national_id(self, nid, exclude_id=None):
        for r in self.rows.values():
            if r["national_id"] == nid and r["id"] != exclude_id:
                return dict(r)
        return None

    def stats(self):
        a = sum(1 for r in self.rows.values() if not r["is_archived"])
        return {"active": a, "archived": len(self.rows) - a}


def sample(**over):
    data = {
        "full_name": "محمد أحمد علي",
        "phone": "01012345678",
        "gender": "male",
        "phone2": "", "national_id": "", "birth_date": None, "address": "",
        "blood_type": "", "allergies": "", "chronic_diseases": "",
        "current_medications": "", "notes": "",
    }
    data.update(over)
    return data
