# Shiksha Nigrani — Production Deployment & Backup Manual

## 1. Low-Cost VPS Deployment (Ubuntu 22.04 / 24.04 LTS)

Shiksha Nigrani is engineered for efficient deployment on budget cloud infrastructure (e.g., 2 vCPU, 4GB RAM VPS).

### Step 1: System Preparation
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y docker.io docker-compose git nginx certbot python3-certbot-nginx
sudo systemctl enable docker
```

### Step 2: Clone & Configure
```bash
git clone https://github.com/shiksha-nigrani/platform.git /opt/shiksha-nigrani
cd /opt/shiksha-nigrani
cp .env.example .env
# Edit .env with production passwords and JWT secrets
nano .env
```

### Step 3: Launch with Docker Compose
```bash
docker-compose up -d --build
docker-compose exec backend alembic upgrade head
docker-compose exec backend python app/seed/run_seed.py
```

### Step 4: Reverse Proxy & SSL (Nginx + Let's Encrypt)
```nginx
server {
    server_name shikshanigrani.org www.shikshanigrani.org;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
```bash
sudo certbot --nginx -d shikshanigrani.org -d www.shikshanigrani.org
```

---

## 2. Automated Daily Backup Strategy

Create `/etc/cron.daily/shiksha_nigrani_backup.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/shiksha_nigrani"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p "$BACKUP_DIR"

# 1. PostgreSQL Database Dump
docker exec -t shiksha_nigrani_db pg_dump -U sn_admin shiksha_nigrani | gzip > "$BACKUP_DIR/db_$DATE.sql.gz"

# 2. Evidence Storage Vault Backup
tar -czf "$BACKUP_DIR/evidence_$DATE.tar.gz" -C /opt/shiksha-nigrani storage/private_evidence

# 3. Retain only last 30 days
find "$BACKUP_DIR" -type f -mtime +30 -delete
```
```bash
sudo chmod +x /etc/cron.daily/shiksha_nigrani_backup.sh
```
