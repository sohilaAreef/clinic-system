import logging
from contextlib import contextmanager

import mysql.connector
from mysql.connector import Error

from app import config
from app.errors import DatabaseFailure, DatabaseUnavailable, DuplicateNationalId

log = logging.getLogger(__name__)


def get_connection():
    try:
        return mysql.connector.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            database=config.DB_NAME,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            charset="utf8mb4",
            connection_timeout=5,
        )
    except Error as exc:
        log.error("DB connection failed: %s", exc)
        raise DatabaseUnavailable(
            "تعذر الاتصال بقاعدة البيانات.\n"
            "تأكد أن خدمة MySQL تعمل وأن بيانات الاتصال في ملف .env صحيحة."
        ) from exc


@contextmanager
def db_cursor(commit=False):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            yield cur
            if commit:
                conn.commit()
        except Exception:
            try:
                conn.rollback()
            except Error:
                pass
            raise
        finally:
            cur.close()
    except Error as exc:
        log.exception("DB operation failed")
        if exc.errno == 1062:  # قيمة مكررة (الرقم القومي هو الوحيد UNIQUE)
            raise DuplicateNationalId("الرقم القومي مسجل لمريض آخر.") from exc
        raise DatabaseFailure("فشلت العملية على قاعدة البيانات. راجع ملف logs/app.log") from exc
    finally:
        conn.close()


if __name__ == "__main__":
    with db_cursor() as cur:
        cur.execute("SELECT COUNT(*) AS c FROM patients")
        print("Connected. Patients:", cur.fetchone()["c"])