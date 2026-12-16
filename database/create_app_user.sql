CREATE USER IF NOT EXISTS 'clinic_app'@'localhost' IDENTIFIED BY 'PUT_PASSWORD_HERE';
ALTER USER 'clinic_app'@'localhost' IDENTIFIED BY 'PUT_PASSWORD_HERE';
GRANT SELECT, INSERT, UPDATE ON clinic_db.* TO 'clinic_app'@'localhost';
FLUSH PRIVILEGES;

SHOW GRANTS FOR 'clinic_app'@'localhost';
DESCRIBE clinic_db.patients;