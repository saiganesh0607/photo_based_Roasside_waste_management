-- ============================================================
-- Roadside Waste Management System — Database Schema
-- Team: RoadSafe College Project (2026)
-- ============================================================

CREATE DATABASE IF NOT EXISTS roadside_wms CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE roadside_wms;

-- ------------------------------------------------------------
-- Table: users
-- Stores citizen and officer accounts
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    mobile      VARCHAR(15)  NOT NULL,
    email       VARCHAR(120) UNIQUE,
    role        ENUM('citizen', 'officer', 'admin') DEFAULT 'citizen',
    password    VARCHAR(255),
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Table: workers
-- Field workers responsible for cleaning
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS workers (
    worker_id       INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL,
    mobile          VARCHAR(15)  NOT NULL,
    assigned_area   VARCHAR(150),
    availability    ENUM('available', 'busy', 'off_duty') DEFAULT 'available',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- Table: roads
-- Known roads and areas in the system
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS roads (
    road_id     INT AUTO_INCREMENT PRIMARY KEY,
    road_name   VARCHAR(200) NOT NULL,
    area        VARCHAR(150),
    latitude    DECIMAL(10, 8),
    longitude   DECIMAL(11, 8)
);

-- ------------------------------------------------------------
-- Table: complaints
-- Core table — citizen-submitted waste complaints
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS complaints (
    complaint_id        VARCHAR(20)  PRIMARY KEY,   -- e.g. RWM-2026-00001
    citizen_name        VARCHAR(100) NOT NULL,
    citizen_mobile      VARCHAR(15)  NOT NULL,
    category            ENUM('Garbage', 'Pothole', 'Manhole', 'Other') NOT NULL,
    description         TEXT,
    image_path          VARCHAR(300),
    latitude            DECIMAL(10, 8),
    longitude           DECIMAL(11, 8),
    location_text       VARCHAR(300),
    status              ENUM(
                            'Reported',
                            'Verified',
                            'Assigned',
                            'In Progress',
                            'Cleaned',
                            'Closed'
                        ) DEFAULT 'Reported',
    priority            ENUM('Low', 'Medium', 'High') DEFAULT 'Medium',
    assigned_worker_id  INT,
    assigned_worker     VARCHAR(100),
    ai_category         VARCHAR(50),     -- AI-detected category (if model connected)
    ai_note             TEXT,            -- AI result note/disclaimer
    officer_notes       TEXT,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (assigned_worker_id) REFERENCES workers(worker_id) ON DELETE SET NULL
);

-- ------------------------------------------------------------
-- Table: status_history
-- Tracks every status change for audit trail
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS status_history (
    history_id      INT AUTO_INCREMENT PRIMARY KEY,
    complaint_id    VARCHAR(20) NOT NULL,
    old_status      VARCHAR(30),
    new_status      VARCHAR(30) NOT NULL,
    changed_by      VARCHAR(100),
    changed_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    notes           TEXT,
    FOREIGN KEY (complaint_id) REFERENCES complaints(complaint_id) ON DELETE CASCADE
);

-- ============================================================
-- DEMO SEED DATA — Clearly marked as sample/demonstration data
-- Remove or replace before production deployment
-- ============================================================

-- Demo officer account (password: demo123 — change in production)
INSERT INTO users (name, mobile, email, role, password) VALUES
('Officer Ramesh Kumar', '9876543210', 'officer@roadsafe.local', 'officer', 'demo123');

-- Demo workers
INSERT INTO workers (name, mobile, assigned_area, availability) VALUES
('Suresh Patel',   '9000000001', 'Zone A - Main Road',       'available'),
('Mohan Yadav',    '9000000002', 'Zone B - Market Area',     'available'),
('Kavitha Devi',   '9000000003', 'Zone C - Residential',     'busy'),
('Raju Bhatia',    '9000000004', 'Zone D - Industrial Area', 'available'),
('Sita Kumari',    '9000000005', 'Zone A - Main Road',       'off_duty');

-- Demo roads
INSERT INTO roads (road_name, area, latitude, longitude) VALUES
('NH-44 Service Road',    'Zone A', 17.3850, 78.4867),
('Market Street',         'Zone B', 17.3900, 78.4900),
('Gandhi Nagar Road',     'Zone C', 17.3800, 78.4800),
('Industrial Bypass',     'Zone D', 17.3750, 78.4950),
('Old Bus Stand Road',    'Zone B', 17.3870, 78.4870);

-- Demo complaints (sample data for officer dashboard testing)
INSERT INTO complaints (
    complaint_id, citizen_name, citizen_mobile, category, description,
    image_path, latitude, longitude, location_text,
    status, priority, assigned_worker, assigned_worker_id
) VALUES
(
    'RWM-2026-00001', 'Anil Sharma', '9811122233', 'Garbage',
    'Large pile of garbage dumped near the bus stop. Foul smell. Has been there for 3 days.',
    NULL, 17.3855, 78.4872, 'Near Bus Stop, NH-44 Service Road, Zone A',
    'Assigned', 'High', 'Suresh Patel', 1
),
(
    'RWM-2026-00002', 'Meena Verma', '9833344455', 'Pothole',
    'Deep pothole on the left side of the road. Dangerous for two-wheelers especially at night.',
    NULL, 17.3902, 78.4905, 'Market Street, opposite State Bank, Zone B',
    'Reported', 'High', NULL, NULL
),
(
    'RWM-2026-00003', 'Rajesh Gupta', '9855566677', 'Garbage',
    'Garbage overflowing from the bin. Bin has not been cleared for over a week.',
    NULL, 17.3805, 78.4810, 'Gandhi Nagar Road, near School Gate, Zone C',
    'Cleaned', 'Medium', 'Kavitha Devi', 3
),
(
    'RWM-2026-00004', 'Sunita Patil', '9877788899', 'Manhole',
    'Open manhole without a cover. Very dangerous. Located in the middle of the footpath.',
    NULL, 17.3760, 78.4958, 'Industrial Bypass, Sector 3 Entry, Zone D',
    'In Progress', 'High', 'Raju Bhatia', 4
),
(
    'RWM-2026-00005', 'Vikram Nair', '9899900011', 'Garbage',
    'Construction debris dumped on the road. Blocking one lane.',
    NULL, 17.3875, 78.4875, 'Old Bus Stand Road, Zone B',
    'Verified', 'Medium', NULL, NULL
);

-- Demo status history for complaint 1
INSERT INTO status_history (complaint_id, old_status, new_status, changed_by, notes) VALUES
('RWM-2026-00001', NULL,       'Reported', 'System',              'Complaint submitted by citizen'),
('RWM-2026-00001', 'Reported', 'Verified', 'Officer Ramesh Kumar', 'Location verified on map'),
('RWM-2026-00001', 'Verified', 'Assigned', 'Officer Ramesh Kumar', 'Assigned to Suresh Patel, Zone A');
