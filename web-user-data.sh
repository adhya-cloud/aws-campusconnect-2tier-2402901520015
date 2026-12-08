#!/bin/bash
# CampusConnect EC2 user data (Amazon Linux 2023). Replace these six values only
# at launch time. Never commit a filled-in copy to GitHub.
RDS_ENDPOINT="REPLACE_WITH_RDS_ENDPOINT"
RDS_PASSWORD="REPLACE_WITH_RDS_PASSWORD"
EFS_ID="REPLACE_WITH_EFS_ID"
GITHUB_USER="REPLACE_WITH_GITHUB_USERNAME"
ROLL_NO="2402901520015"
STUDENT_NAME="REPLACE_WITH_YOUR_NAME"

set -Eeuo pipefail
exec > >(tee /var/log/campusconnect-setup.log | logger -t campusconnect-setup -s 2>/dev/console) 2>&1

dnf update -y
dnf install -y python3 python3-pip git amazon-efs-utils nginx
install -d -m 0755 /opt/campusconnect /mnt/efs/photos

for attempt in {1..12}; do
  if mount -t efs -o tls "${EFS_ID}:/" /mnt/efs; then break; fi
  sleep 10
done
mountpoint -q /mnt/efs || { echo "EFS mount failed"; exit 1; }
mkdir -p /mnt/efs/photos
grep -q "${EFS_ID}:/" /etc/fstab || echo "${EFS_ID}:/ /mnt/efs efs _netdev,tls 0 0" >> /etc/fstab

git clone --depth 1 "https://github.com/${GITHUB_USER}/aws-campusconnect-2tier-${ROLL_NO}.git" /opt/campusconnect/repo
python3 -m venv /opt/campusconnect/venv
/opt/campusconnect/venv/bin/pip install --upgrade pip
/opt/campusconnect/venv/bin/pip install -r /opt/campusconnect/repo/app/requirements.txt

cat > /etc/campusconnect.env <<EOF
DB_HOST=${RDS_ENDPOINT}
DB_NAME=studentdb
DB_USER=admin
DB_PASSWORD=${RDS_PASSWORD}
PHOTO_DIR=/mnt/efs/photos
APP_SECRET=$(openssl rand -hex 32)
PORT=8080
EOF
chmod 600 /etc/campusconnect.env

cat > /etc/systemd/system/campusconnect.service <<'EOF'
[Unit]
Description=CampusConnect student directory
After=network-online.target remote-fs.target
Wants=network-online.target

[Service]
User=ec2-user
Group=ec2-user
WorkingDirectory=/opt/campusconnect/repo/app
EnvironmentFile=/etc/campusconnect.env
ExecStart=/opt/campusconnect/venv/bin/gunicorn --workers 2 --bind 0.0.0.0:8080 app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
cat > /etc/nginx/conf.d/campusconnect.conf <<'EOF'
server {
    listen 80 default_server;
    server_name _;
    location / {
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_pass http://127.0.0.1:8080;
    }
}
EOF
rm -f /etc/nginx/conf.d/default.conf
systemctl enable --now nginx
chown -R ec2-user:ec2-user /opt/campusconnect
systemctl daemon-reload
systemctl enable --now campusconnect
echo "CampusConnect setup complete for ${STUDENT_NAME}"
