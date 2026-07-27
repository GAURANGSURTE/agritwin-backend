-- AgriTwin MySQL schema (reference only - db.create_all() in app.py
-- creates these automatically from the SQLAlchemy models on first run).
-- Useful if you want to inspect/migrate the schema manually.

CREATE DATABASE IF NOT EXISTS agritwin CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE agritwin;

CREATE TABLE farmers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    mobile VARCHAR(15) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    state VARCHAR(80) NOT NULL,
    district VARCHAR(80),
    native_language VARCHAR(5) DEFAULT 'hi',
    crop VARCHAR(80),
    farm_size_acres FLOAT,
    planting_date DATE,
    latitude FLOAT,
    longitude FLOAT,
    profile_image_path VARCHAR(255),
    last_photo_upload_at DATETIME,
    weekly_reminder_pending BOOLEAN DEFAULT FALSE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_mobile (mobile)
) ENGINE=InnoDB;

CREATE TABLE diagnoses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT NOT NULL,
    image_path VARCHAR(255) NOT NULL,
    disease_label VARCHAR(80) NOT NULL,
    confidence FLOAT NOT NULL,
    severity VARCHAR(20),
    recommendation_text TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE weather_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT NOT NULL,
    temp_c FLOAT,
    humidity_pct FLOAT,
    rain_mm FLOAT,
    wind_kmh FLOAT,
    condition VARCHAR(80),
    is_severe BOOLEAN DEFAULT FALSE,
    severe_reason VARCHAR(255),
    fetched_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE sms_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT NOT NULL,
    category VARCHAR(30),
    language VARCHAR(5),
    message_en TEXT,
    message_localized TEXT,
    status VARCHAR(20) DEFAULT 'queued',
    provider_id VARCHAR(120),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE chat_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT NOT NULL,
    incoming_text TEXT,
    reply_text TEXT,
    language VARCHAR(5),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Create an admin login for the admin console (password: change on first login!)
-- Generate a real hash with: python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('yourpassword'))"
-- INSERT INTO farmers (name, mobile, password_hash, state, native_language, is_admin)
-- VALUES ('Admin', '9999999999', '<paste hash here>', 'Maharashtra', 'en', TRUE);
