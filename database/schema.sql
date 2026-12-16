CREATE DATABASE IF NOT EXISTS clinic_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE clinic_db;

CREATE TABLE IF NOT EXISTS patients (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(150) NOT NULL,
  search_name VARCHAR(150) NOT NULL,
  phone VARCHAR(20) NOT NULL,
  phone2 VARCHAR(20),
  national_id CHAR(14) UNIQUE,
  gender ENUM('male','female') NOT NULL,
  birth_date DATE,
  address VARCHAR(255),
  blood_type ENUM('A+','A-','B+','B-','AB+','AB-','O+','O-'),
  allergies TEXT,
  chronic_diseases TEXT,
  current_medications TEXT,
  notes TEXT,
  is_archived BOOLEAN NOT NULL DEFAULT FALSE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_name (search_name),
  INDEX idx_phone (phone)
);