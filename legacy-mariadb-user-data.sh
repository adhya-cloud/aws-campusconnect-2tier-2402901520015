#!/bin/bash
# Temporary legacy source for the DMS exercise. Replace the password before
# launching; do not commit a filled-in copy. Delete this EC2 after migration.
LEGACY_DB_PASSWORD="REPLACE_WITH_LEGACY_DB_PASSWORD"
set -Eeuo pipefail
exec > >(tee /var/log/legacy-db-setup.log | logger -t legacy-db-setup -s 2>/dev/console) 2>&1

dnf update -y
dnf install -y mariadb105-server
systemctl enable --now mariadb
mysql <<SQL
CREATE DATABASE IF NOT EXISTS studentdb CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'legacy_user'@'%' IDENTIFIED BY '${LEGACY_DB_PASSWORD}';
GRANT SELECT, REPLICATION CLIENT, REPLICATION SLAVE ON *.* TO 'legacy_user'@'%';
USE studentdb;
CREATE TABLE IF NOT EXISTS students (
  student_id VARCHAR(30) PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(190) NOT NULL,
  course VARCHAR(120) NOT NULL
);
INSERT INTO students VALUES
('CC-1001','Aarav Sharma','aarav.sharma@example.edu','Computer Science'),
('CC-1002','Aisha Patel','aisha.patel@example.edu','Business Administration'),
('CC-1003','Arjun Mehta','arjun.mehta@example.edu','Mechanical Engineering'),
('CC-1004','Diya Nair','diya.nair@example.edu','Psychology'),
('CC-1005','Kabir Rao','kabir.rao@example.edu','Computer Science'),
('CC-1006','Mira Iyer','mira.iyer@example.edu','Biology'),
('CC-1007','Rohan Gupta','rohan.gupta@example.edu','Economics'),
('CC-1008','Ananya Das','ananya.das@example.edu','Design'),
('CC-1009','Ishaan Verma','ishaan.verma@example.edu','Physics'),
('CC-1010','Sara Khan','sara.khan@example.edu','Mathematics'),
('CC-1011','Neel Joshi','neel.joshi@example.edu','Computer Science'),
('CC-1012','Tara Menon','tara.menon@example.edu','English Literature'),
('CC-1013','Dev Malhotra','dev.malhotra@example.edu','Electrical Engineering'),
('CC-1014','Zoya Ali','zoya.ali@example.edu','Chemistry'),
('CC-1015','Vihaan Kapoor','vihaan.kapoor@example.edu','Data Science'),
('CC-1016','Ira Chawla','ira.chawla@example.edu','History'),
('CC-1017','Aditya Sen','aditya.sen@example.edu','Civil Engineering'),
('CC-1018','Myra Bose','myra.bose@example.edu','Environmental Studies'),
('CC-1019','Reyansh Shah','reyansh.shah@example.edu','Statistics'),
('CC-1020','Kiara Fernandes','kiara.fernandes@example.edu','Media Studies')
ON DUPLICATE KEY UPDATE full_name=VALUES(full_name);
SQL
echo "Legacy MariaDB studentdb ready with 20 sample records"
