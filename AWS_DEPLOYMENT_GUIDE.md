# Complete AWS Deployment Guide for Pharmacy Application

## Overview
This guide walks through deploying your Django Pharmacy application on AWS using:
- **EC2** (Ubuntu 22.04 LTS) for the application server
- **RDS PostgreSQL** for the database
- **Gunicorn** as the WSGI application server
- **Nginx** as the reverse proxy
- **Let's Encrypt** for SSL/TLS certificates

---

## Prerequisites
1. AWS Account with appropriate IAM permissions
2. Domain name (for SSL certificates)
3. SSH client for terminal access
4. Basic Linux/Ubuntu knowledge

---

## Step 1: Create AWS Resources

### 1.1 Create EC2 Instance
```bash
# Instance type: t3.micro or t3.small (for testing/small apps)
# AMI: Ubuntu 22.04 LTS
# Storage: 30GB (gp3)
# Security Group: Allow ports 22 (SSH), 80 (HTTP), 443 (HTTPS)
# Key Pair: Create and download your .pem file
```

### 1.2 Allocate Elastic IP
```bash
# Allocate an Elastic IP to keep your public IP constant
# Associate it with your EC2 instance
```

### 1.3 Create RDS PostgreSQL Database
```bash
# Engine: PostgreSQL 14 or higher
# Instance class: db.t3.micro
# Storage: 20GB gp3
# Multi-AZ: No (for testing) / Yes (for production)
# Create database: pharmacy_db
# Create master user: pharmacy_user
# Enable automated backups: 7 days
# Publicly accessible: No (access via EC2 security group)
```

### 1.4 Configure Security Groups
```
EC2 Security Group:
- Inbound SSH (port 22): Your IP
- Inbound HTTP (port 80): 0.0.0.0/0
- Inbound HTTPS (port 443): 0.0.0.0/0
- Outbound: All (default)

RDS Security Group:
- Inbound PostgreSQL (port 5432): EC2 Security Group
- Outbound: All (default)
```

---

## Step 2: Initial Server Setup

### 2.1 Connect to EC2 Instance
```bash
# Change permissions on your key file
chmod 400 your-key.pem

# SSH into the instance
ssh -i your-key.pem ubuntu@your-elastic-ip
```

### 2.2 Update System Packages
```bash
sudo apt update
sudo apt upgrade -y

# Install required packages
sudo apt install -y \
    python3-pip \
    python3-venv \
    python3-dev \
    postgresql-client \
    git \
    curl \
    wget \
    nginx \
    certbot \
    python3-certbot-nginx \
    supervisor \
    build-essential \
    libpq-dev
```

### 2.3 Create Application User
```bash
# Create a dedicated user for the app
sudo useradd -m -s /bin/bash pharmacy
sudo usermod -aG sudo pharmacy

# Switch to the new user
sudo su - pharmacy
```

---

## Step 3: Deploy Application

### 3.1 Clone Repository
```bash
cd /home/ubuntu
git clone https://github.com/your-repo/pharmacy.git
cd pharmacy
```

### 3.2 Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
pip install gunicorn psycopg2-binary python-decouple whitenoise
```

### 3.3 Configure Environment Variables
```bash
# Copy and edit the .env file
cp .env.example .env
nano .env

# Set the following:
# - DEBUG=False
# - SECRET_KEY=<generate-a-secure-key>
# - ALLOWED_HOSTS=your-domain.com,www.your-domain.com
# - DB_NAME=pharmacy_db
# - DB_USER=pharmacy_user
# - DB_PASSWORD=<your-rds-password>
# - DB_HOST=<your-rds-endpoint>
# - DB_PORT=5432
```

### 3.4 Generate Django Secret Key
```bash
python3 manage.py shell
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
# Exit and put this in your .env file
exit()
```

### 3.5 Run Database Migrations
```bash
# First, ensure you can connect to RDS
DJANGO_SETTINGS_MODULE=Project.settings_production python3 manage.py migrate

# Create superuser
DJANGO_SETTINGS_MODULE=Project.settings_production python3 manage.py createsuperuser

# Collect static files
DJANGO_SETTINGS_MODULE=Project.settings_production python3 manage.py collectstatic --noinput
```

---

## Step 4: Configure Gunicorn

### 4.1 Test Gunicorn
```bash
cd /home/ubuntu/pharmacy
source venv/bin/activate

# Test with basic command
gunicorn --workers 3 --bind 127.0.0.1:8000 --env DJANGO_SETTINGS_MODULE=Project.settings_production Project.wsgi:application

# Should see: Listening at: http://127.0.0.1:8000
```

### 4.2 Create Gunicorn Systemd Service
```bash
sudo nano /etc/systemd/system/gunicorn.service

# Copy the contents from gunicorn.service file
# Edit paths to match your setup:
# - WorkingDirectory=/home/ubuntu/pharmacy
# - ExecStart path to your venv Python

# Important paths to customize:
# /home/ubuntu/pharmacy/venv/bin/gunicorn
# /home/ubuntu/pharmacy/.env
# /var/log/gunicorn/ (create this directory)
```

### 4.3 Create Log Directory
```bash
sudo mkdir -p /var/log/gunicorn
sudo chown ubuntu:ubuntu /var/log/gunicorn
sudo chmod 755 /var/log/gunicorn
```

### 4.4 Enable and Start Gunicorn
```bash
sudo systemctl daemon-reload
sudo systemctl enable gunicorn
sudo systemctl start gunicorn
sudo systemctl status gunicorn

# Check logs
sudo journalctl -u gunicorn -n 20 -f
```

---

## Step 5: Configure Nginx

### 5.1 Set Up Nginx
```bash
# Copy nginx configuration
sudo cp nginx_config.conf /etc/nginx/sites-available/pharmacy

# Edit the configuration
sudo nano /etc/nginx/sites-available/pharmacy

# Change the following paths:
# alias /home/ubuntu/pharmacy/staticfiles/;
# alias /home/ubuntu/pharmacy/media/;
# WorkingDirectory=/home/ubuntu/pharmacy

# Change domain names:
# server_name your-domain.com www.your-domain.com;
```

### 5.2 Enable Nginx Site
```bash
# Remove default site
sudo rm /etc/nginx/sites-enabled/default

# Enable your site
sudo ln -s /etc/nginx/sites-available/pharmacy /etc/nginx/sites-enabled/

# Update your domain in nginx config first!
sudo nano /etc/nginx/sites-available/pharmacy
```

### 5.3 Test Nginx Configuration
```bash
sudo nginx -t

# Should output: nginx: configuration file test is successful
```

### 5.4 Enable and Start Nginx
```bash
sudo systemctl enable nginx
sudo systemctl start nginx
sudo systemctl status nginx

# Check logs
sudo tail -f /var/log/nginx/pharmacy_error.log
sudo tail -f /var/log/nginx/pharmacy_access.log
```

---

## Step 6: Set Up SSL Certificate (Let's Encrypt)

### 6.1 Prepare for Certbot
```bash
# Update your domain in the nginx config (you should have done this already)

# Create web root for Let's Encrypt
sudo mkdir -p /var/www/certbot
sudo chown -R ubuntu:ubuntu /var/www/certbot
```

### 6.2 Obtain SSL Certificate
```bash
# Use certbot to obtain certificate
sudo certbot certonly --webroot \
    -w /var/www/certbot \
    -d your-domain.com \
    -d www.your-domain.com \
    --agree-tos \
    --no-eff-email \
    --email your-email@example.com

# Certificate paths will be:
# /etc/letsencrypt/live/your-domain.com/fullchain.pem
# /etc/letsencrypt/live/your-domain.com/privkey.pem
```

### 6.3 Update Nginx Configuration
```bash
sudo nano /etc/nginx/sites-available/pharmacy

# Update these lines:
# ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
# ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

# Test and reload
sudo nginx -t
sudo systemctl reload nginx
```

### 6.4 Auto-Renew SSL Certificates
```bash
# Check if certbot timer is running
sudo systemctl status certbot.timer

# Test renewal process
sudo certbot renew --dry-run

# If successful, certbot will auto-renew 30 days before expiration
```

---

## Step 7: Fix Permissions

```bash
# Ensure proper permissions
sudo chown -R ubuntu:ubuntu /home/ubuntu/pharmacy
sudo chmod -R 755 /home/ubuntu/pharmacy
sudo chmod 700 /home/ubuntu/pharmacy/.env

# Make sure Nginx can read static/media files
sudo chown -R nobody:nogroup /home/ubuntu/pharmacy/staticfiles
sudo chown -R nobody:nogroup /home/ubuntu/pharmacy/media
sudo chmod -R 755 /home/ubuntu/pharmacy/staticfiles
sudo chmod -R 755 /home/ubuntu/pharmacy/media
```

---

## Step 8: Verify Deployment

### 8.1 Check All Services
```bash
# Check Gunicorn
sudo systemctl status gunicorn

# Check Nginx
sudo systemctl status nginx

# Check logs
sudo journalctl -u gunicorn -n 20
sudo tail -f /var/log/nginx/pharmacy_error.log
```

### 8.2 Test the Application
```bash
# From your local machine, visit:
# http://your-domain.com (should redirect to HTTPS)
# https://your-domain.com (should show your app)
# https://your-domain.com/admin-dashboard/
# https://your-domain.com/api/medicines/
```

### 8.3 Database Connection Test
```bash
# SSH into EC2 and test database connection
DJANGO_SETTINGS_MODULE=Project.settings_production python3 manage.py dbshell

# Should connect to PostgreSQL. Exit with \q
```

---

## Troubleshooting

### Gunicorn Won't Start
```bash
# Check logs
sudo journalctl -u gunicorn -n 50 -p err

# Test gunicorn manually
cd /home/ubuntu/pharmacy
source venv/bin/activate
DJANGO_SETTINGS_MODULE=Project.settings_production \
gunicorn --workers 3 --bind 127.0.0.1:8000 Project.wsgi:application
```

### Database Connection Errors
```bash
# Verify RDS endpoint and credentials
PGPASSWORD=your-password psql -h your-rds-endpoint -U pharmacy_user -d pharmacy_db -c "SELECT 1"

# Check security group rules
# EC2 should be able to reach RDS on port 5432
```

### Static Files Not Loading
```bash
# Collect static files again
DJANGO_SETTINGS_MODULE=Project.settings_production python3 manage.py collectstatic --noinput

# Check Nginx access to staticfiles directory
sudo ls -la /home/ubuntu/pharmacy/staticfiles/
```

### SSL Certificate Issues
```bash
# Check certificate expiration
sudo certbot certificates

# Force renewal
sudo certbot renew --force-renewal

# Test renewal
sudo certbot renew --dry-run
```

---

## Performance Optimization

### 1. Enable Caching
Update settings_production.py to use Redis caching instead of LocMemCache:

```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

### 2. Database Connection Pooling
Use pgBouncer for connection pooling to PostgreSQL.

### 3. CDN for Static Files
Consider using CloudFront to distribute static assets globally.

### 4. Auto-Scaling
Set up an Auto Scaling Group with EC2 instances behind a load balancer for high availability.

---

## Monitoring and Maintenance

### Set Up CloudWatch Alarms
```bash
# Monitor CPU, Memory, Disk usage, Network
# Alert on errors or unusual activity
```

### Regular Backups
```bash
# RDS: Automated backups enabled (7 days retention)
# EC2: Create AMI snapshots weekly
# Database: Use pg_dump for manual backups
```

### Log Rotation
```bash
# Django logs, Gunicorn logs, Nginx logs are automatically rotated
# Check /etc/logrotate.d for configurations
```

---

## Security Best Practices

✅ **Always use HTTPS** (Let's Encrypt)
✅ **Set DEBUG = False** in production
✅ **Use environment variables** for sensitive data
✅ **Enable firewall rules** (Security Groups)
✅ **Regular security updates** (apt update && apt upgrade)
✅ **Use strong database passwords**
✅ **Enable CloudWatch monitoring**
✅ **Backup database regularly**

---

## Quick Command Reference

```bash
# View application status
sudo systemctl status gunicorn
sudo systemctl status nginx

# Restart services
sudo systemctl restart gunicorn
sudo systemctl restart nginx

# View logs
sudo journalctl -u gunicorn -f
sudo tail -f /var/log/nginx/pharmacy_error.log

# Manage database
DJANGO_SETTINGS_MODULE=Project.settings_production python3 manage.py migrate
DJANGO_SETTINGS_MODULE=Project.settings_production python3 manage.py createsuperuser

# Collect static files
DJANGO_SETTINGS_MODULE=Project.settings_production python3 manage.py collectstatic --noinput

# SSH into app
ssh -i your-key.pem ubuntu@your-elastic-ip

# View Nginx config
sudo cat /etc/nginx/sites-available/pharmacy

# Check certificate
sudo certbot certificates
```

---

## Need Help?

- Django Documentation: https://docs.djangoproject.com/
- Gunicorn Documentation: https://docs.gunicorn.org/
- Nginx Documentation: https://nginx.org/en/docs/
- AWS Documentation: https://docs.aws.amazon.com/
- Let's Encrypt: https://letsencrypt.org/

---

**Last Updated:** February 2026
**Version:** 1.0
