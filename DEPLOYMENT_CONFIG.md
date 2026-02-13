# Production Deployment Configuration Guide

## Overview
This directory contains all necessary configuration files and scripts for deploying the Pharmacy application to AWS. All files work together to create a secure, scalable production environment.

---

## 📁 Files Included

### Configuration Files

#### 1. **requirements.txt**
   - Lists all Python dependencies
   - Used during deployment: `pip install -r requirements.txt`
   - Key packages:
     - Django 6.0.2
     - djangorestframework 3.16.1
     - gunicorn 23.0.0 (WSGI server)
     - psycopg2-binary (PostgreSQL driver)
     - whitenoise 6.6.0 (Static file serving)
     - python-decouple (Environment variable management)

#### 2. **Project/settings_production.py**
   - Django settings specifically for production
   - Extends base settings.py with:
     - HTTPS enforcement
     - Security headers (HSTS, X-Frame-Options, etc.)
     - PostgreSQL database configuration
     - Static files serving with WhiteNoise
     - Logging to files
     - Email configuration for notifications
   - Usage: Set `DJANGO_SETTINGS_MODULE=Project.settings_production`

#### 3. **gunicorn_config.py**
   - Gunicorn application server configuration
   - Configures:
     - Worker processes (2 × CPU_count + 1)
     - Timeout settings
     - Logging to files
     - Worker behavior
   - Can be used with: `gunicorn --config gunicorn_config.py Project.wsgi:application`

#### 4. **gunicorn.service**
   - Systemd service file for Gunicorn
   - Location: `/etc/systemd/system/gunicorn.service`
   - Enables Gunicorn to:
     - Auto-start on server reboot
     - Auto-restart on failure
     - Run as `www-data` user
     - Output logs to systemd journal
   - Commands:
     ```bash
     sudo systemctl start gunicorn
     sudo systemctl stop gunicorn
     sudo systemctl restart gunicorn
     sudo systemctl status gunicorn
     ```

#### 5. **nginx_config.conf**
   - Nginx web server configuration
   - Location: `/etc/nginx/sites-available/pharmacy`
   - Features:
     - HTTP to HTTPS redirect
     - SSL/TLS with Let's Encrypt
     - Static file caching (30 days)
     - Media file caching (7 days)
     - Gzip compression
     - Security headers
     - Reverse proxy to Gunicorn
   - Commands:
     ```bash
     sudo systemctl start nginx
     sudo systemctl reload nginx
     sudo nginx -t  # Test configuration
     ```

#### 6. **.env.example**
   - Template for environment variables
   - Copy to `.env` and fill with real values
   - Never commit `.env` to version control
   - Variables include:
     - Django SECRET_KEY
     - Database credentials
     - Email configuration
     - AWS S3 settings (optional)
     - SSL settings

---

## 🚀 Quick Start Deployment

### Option 1: Automated Deployment (Recommended)

```bash
# On your EC2 instance
chmod +x deploy.sh
./deploy.sh

# Follow the interactive prompts
```

### Option 2: Manual Deployment

Follow the detailed steps in **AWS_DEPLOYMENT_GUIDE.md**

---

## 🔒 Security Configuration

### HTTPS/SSL Setup
```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain certificate
sudo certbot certonly --webroot \
    -w /var/www/certbot \
    -d your-domain.com \
    -d www.your-domain.com

# Auto-renewal (automatically configured)
sudo systemctl enable certbot.timer
```

### Environment Variables (.env)
```env
DEBUG=False
SECRET_KEY=<generate-new-key>
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

DB_NAME=pharmacy_db
DB_USER=pharmacy_user
DB_PASSWORD=<secure-password>
DB_HOST=your-rds-endpoint.amazonaws.com
DB_PORT=5432

SECURE_SSL_REDIRECT=True
SECURE_HSTS_SECONDS=31536000
```

### Database Setup (AWS RDS PostgreSQL)

```sql
-- Connect to RDS Master DB
-- Run these commands:

CREATE DATABASE pharmacy_db;
CREATE USER pharmacy_user WITH PASSWORD 'your-secure-password';
ALTER ROLE pharmacy_user SET client_encoding TO 'utf8';
ALTER ROLE pharmacy_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE pharmacy_user SET default_transaction_deferrable TO on;
GRANT ALL PRIVILEGES ON DATABASE pharmacy_db TO pharmacy_user;
```

---

## 📊 Service Architecture

```
Internet (HTTPS)
    ↓
Nginx (Reverse Proxy, SSL termination)
    ↓
Gunicorn (WSGI Application Server - port 8000)
    ↓
Django Application
    ↓
PostgreSQL (RDS)
```

---

## 🔧 Configuration Checklist

### Before Deployment
- [ ] Create AWS Account and EC2 instance (t3.small or larger)
- [ ] Create RDS PostgreSQL database
- [ ] Register domain name
- [ ] Configure Security Groups (open ports 22, 80, 443)
- [ ] Create Elastic IP for EC2

### During Deployment
- [ ] Copy all configuration files
- [ ] Update domain names in nginx_config.conf
- [ ] Set up environment variables in .env
- [ ] Run database migrations
- [ ] Collect static files
- [ ] Set up SSL certificate with Certbot
- [ ] Fix file permissions
- [ ] Start all services

### Post-Deployment
- [ ] Test application at domain
- [ ] Verify SSL certificate (https)
- [ ] Check API endpoints (/api/medicines/, /api/doctors/)
- [ ] Test admin dashboard
- [ ] Monitor logs and services
- [ ] Set up regular backups

---

## 📝 Service Management Commands

### Gunicorn
```bash
# View status
sudo systemctl status gunicorn

# Start/Stop/Restart
sudo systemctl start gunicorn
sudo systemctl stop gunicorn
sudo systemctl restart gunicorn

# View logs
sudo journalctl -u gunicorn -f
sudo journalctl -u gunicorn -n 50

# Manual test
cd /home/ubuntu/pharmacy
source venv/bin/activate
export DJANGO_SETTINGS_MODULE=Project.settings_production
gunicorn Project.wsgi:application --bind 127.0.0.1:8000
```

### Nginx
```bash
# View status
sudo systemctl status nginx

# Start/Stop/Reload
sudo systemctl start nginx
sudo systemctl stop nginx
sudo systemctl reload nginx

# Test configuration
sudo nginx -t

# View logs
sudo tail -f /var/log/nginx/pharmacy_access.log
sudo tail -f /var/log/nginx/pharmacy_error.log
```

### Django
```bash
cd /home/ubuntu/pharmacy
source venv/bin/activate
export DJANGO_SETTINGS_MODULE=Project.settings_production

# Migrations
python3 manage.py migrate

# Create superuser
python3 manage.py createsuperuser

# Collect static files
python3 manage.py collectstatic --noinput

# Shell
python3 manage.py shell
```

---

## 🐛 Troubleshooting

### Application won't start
```bash
# Check Gunicorn logs
sudo journalctl -u gunicorn -n 100

# Check if port 8000 is in use
sudo lsof -i :8000

# Test Django app directly
cd /home/ubuntu/pharmacy
source venv/bin/activate
export DJANGO_SETTINGS_MODULE=Project.settings_production
python3 manage.py check
```

### Database connection issues
```bash
# Test RDS connection
psql -h your-rds-endpoint -U pharmacy_user -d pharmacy_db

# Check security group rules
# Ensure EC2 can reach RDS on port 5432
```

### Static files not loading
```bash
# Collect static files
export DJANGO_SETTINGS_MODULE=Project.settings_production
python3 manage.py collectstatic --noinput

# Check Nginx can access files
sudo ls -la /home/ubuntu/pharmacy/staticfiles/

# Reload Nginx
sudo systemctl reload nginx
```

### SSL certificate issues
```bash
# Check certificate
sudo certbot certificates

# Renew certificate
sudo certbot renew --force-renewal

# Test renewal
sudo certbot renew --dry-run
```

---

## 📚 Important Paths

| Item | Path |
|------|------|
| Application | `/home/ubuntu/pharmacy` |
| Virtual Env | `/home/ubuntu/pharmacy/venv` |
| Django Settings (Production) | `/home/ubuntu/pharmacy/Project/settings_production.py` |
| Nginx Config | `/etc/nginx/sites-available/pharmacy` |
| Gunicorn Service | `/etc/systemd/system/gunicorn.service` |
| Static Files | `/home/ubuntu/pharmacy/staticfiles` |
| Media Files | `/home/ubuntu/pharmacy/media` |
| Gunicorn Logs | `/var/log/gunicorn/` |
| Nginx Logs | `/var/log/nginx/` |
| SSL Certificates | `/etc/letsencrypt/live/your-domain.com/` |
| Environment File | `/home/ubuntu/pharmacy/.env` |

---

## 🚨 Security Best Practices

1. **Never commit `.env` to Git**
   - Add to .gitignore: `echo ".env" >> .gitignore`

2. **Use strong database password**
   - At least 16 characters with mixed case and symbols

3. **Keep Django SECRET_KEY secret**
   - Generate new one for production

4. **Enable HTTPS only**
   - `SECURE_SSL_REDIRECT = True`

5. **Regular security updates**
   - `sudo apt update && sudo apt upgrade`

6. **Database backups**
   - Enable RDS automated backups (7-30 days)

7. **Monitor logs**
   - Check for unusual activity
   - Set up CloudWatch alarms

8. **Firewall rules**
   - Only open necessary ports
   - Restrict SSH to specific IPs

---

## 📞 Support Resources

- **Django**: https://docs.djangoproject.com/
- **Django REST Framework**: https://www.django-rest-framework.org/
- **Gunicorn**: https://docs.gunicorn.org/
- **Nginx**: https://nginx.org/en/docs/
- **AWS**: https://docs.aws.amazon.com/
- **Let's Encrypt**: https://letsencrypt.org/

---

## Version Info
- **Django**: 6.0.2
- **Python**: 3.9+
- **Ubuntu**: 22.04 LTS
- **PostgreSQL**: 12+
- **Gunicorn**: 23.0.0
- **Nginx**: 1.22+

---

**Last Updated**: February 2026
**Deployment Type**: AWS EC2 + RDS + Nginx + Gunicorn
