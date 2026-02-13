# Production Deployment Checklist

Use this checklist to ensure your application is properly deployed to AWS.

---

## Pre-Deployment Planning
- [ ] Domain name purchased and registered
- [ ] AWS Account created with appropriate IAM permissions
- [ ] Project tested locally with DEBUG=False
- [ ] All requirements documented in requirements.txt
- [ ] Secret keys and passwords generated
- [ ] Database backup strategy planned

---

## AWS Infrastructure Setup

### EC2 Instance
- [ ] EC2 instance created (Ubuntu 22.04 LTS)
- [ ] Instance type chosen (t3.micro for small, t3.small for medium)
- [ ] Storage configured (30GB minimum)
- [ ] Key pair created and downloaded (.pem file)
- [ ] Elastic IP allocated and associated
- [ ] Note down Elastic IP: `___________________`

### Security Groups
- [ ] EC2 security group created
  - [ ] Inbound: SSH (22) from your IP
  - [ ] Inbound: HTTP (80) from 0.0.0.0/0
  - [ ] Inbound: HTTPS (443) from 0.0.0.0/0
- [ ] RDS security group created
  - [ ] Inbound: PostgreSQL (5432) from EC2 SG
- [ ] Note down RDS endpoint: `___________________`

### RDS PostgreSQL Database
- [ ] RDS instance created (db.t3.micro or larger)
- [ ] Standard deployment selected (Multi-AZ optional)
- [ ] Storage capacity set (20GB minimum)
- [ ] Master username: `pharmacy_user` ✓
- [ ] Master password set to: `___________________`
- [ ] Initial database name: `pharmacy_db` ✓
- [ ] Automated backups enabled (7-30 days)
- [ ] Database publicly accessible: NO
- [ ] Parameter group reviewed for timezone
- [ ] RDS endpoint obtained: `___________________`

### DNS Configuration
- [ ] Domain DNS records updated
  - [ ] A record pointing to Elastic IP
  - [ ] CNAME for www subdomain
  - [ ] TTL set appropriately
- [ ] Domain registrar settings verified

---

## Server Setup (SSH into EC2)

### Initial Configuration
- [ ] Connected to EC2 via SSH
  ```bash
  ssh -i your-key.pem ubuntu@your-elastic-ip
  ```
- [ ] System packages updated
  ```bash
  sudo apt update && sudo apt upgrade -y
  ```
- [ ] Required packages installed
  ```bash
  sudo apt install -y python3-pip python3-venv python3-dev \
    postgresql-client git curl wget nginx certbot \
    python3-certbot-nginx build-essential libpq-dev
  ```
- [ ] Timezone configured
  ```bash
  sudo timedatectl set-timezone UTC
  ```

### Application User & Directory
- [ ] Dedicated 'pharmacy' user created
  ```bash
  sudo useradd -m -s /bin/bash pharmacy
  ```
- [ ] Application directory created
  ```bash
  mkdir -p /home/ubuntu/pharmacy
  ```
- [ ] Proper permissions set
  ```bash
  sudo chown -R ubuntu:ubuntu /home/ubuntu/pharmacy
  ```

---

## Application Deployment

### Code & Environment
- [ ] Repository cloned/pulled
  ```bash
  cd /home/ubuntu/pharmacy
  git clone <your-repo> .
  ```
- [ ] Virtual environment created
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```
- [ ] Dependencies installed
  ```bash
  pip install --upgrade pip setuptools wheel
  pip install -r requirements.txt
  ```
- [ ] .env file created from template
  ```bash
  cp .env.example .env
  ```
- [ ] .env file edited with production values
  ```bash
  nano .env
  ```
- [ ] .env values verified:
  - [ ] SECRET_KEY (new key generated)
  - [ ] DEBUG = False
  - [ ] ALLOWED_HOSTS = your-domain.com
  - [ ] DB_NAME = pharmacy_db
  - [ ] DB_USER = pharmacy_user
  - [ ] DB_PASSWORD = your-rds-password
  - [ ] DB_HOST = your-rds-endpoint
  - [ ] DB_PORT = 5432

### Django Setup
- [ ] Database migrations run
  ```bash
  export DJANGO_SETTINGS_MODULE=Project.settings_production
  python3 manage.py migrate
  ```
- [ ] Superuser created
  ```bash
  python3 manage.py createsuperuser
  ```
- [ ] Static files collected
  ```bash
  python3 manage.py collectstatic --noinput
  ```
- [ ] Settings verified
  ```bash
  python3 manage.py check
  ```
- [ ] Test data loaded (optional):
  - [ ] Add sample medicines
  - [ ] Add sample doctors

---

## Gunicorn Configuration

### Installation & Testing
- [ ] Gunicorn installed (in requirements.txt)
- [ ] Test run successful
  ```bash
  cd /home/ubuntu/pharmacy
  source venv/bin/activate
  DJANGO_SETTINGS_MODULE=Project.settings_production \
  gunicorn --workers 3 --bind 127.0.0.1:8000 Project.wsgi:application
  ```
- [ ] Service file configured
  ```bash
  sudo cp gunicorn.service /etc/systemd/system/
  ```
- [ ] Service file paths updated
  ```bash
  sudo sed -i 's|/home/ubuntu/pharmacy|/home/ubuntu/pharmacy|g' \
    /etc/systemd/system/gunicorn.service
  ```

### Service Management
- [ ] Log directory created
  ```bash
  sudo mkdir -p /var/log/gunicorn
  sudo chown www-data:www-data /var/log/gunicorn
  ```
- [ ] Service daemon reloaded
  ```bash
  sudo systemctl daemon-reload
  ```
- [ ] Service enabled
  ```bash
  sudo systemctl enable gunicorn
  ```
- [ ] Service started
  ```bash
  sudo systemctl start gunicorn
  ```
- [ ] Service status healthy
  ```bash
  sudo systemctl status gunicorn
  ```

---

## Nginx Configuration

### Setup
- [ ] Nginx config file copied and edited
  ```bash
  sudo cp nginx_config.conf /etc/nginx/sites-available/pharmacy
  sudo nano /etc/nginx/sites-available/pharmacy
  ```
- [ ] Domain names updated in config:
  - [ ] server_name updated to your domain
  - [ ] Static file paths verified
  - [ ] Media file paths verified

### Enablement
- [ ] Default site disabled
  ```bash
  sudo rm /etc/nginx/sites-enabled/default
  ```
- [ ] Site enabled
  ```bash
  sudo ln -s /etc/nginx/sites-available/pharmacy /etc/nginx/sites-enabled/
  ```
- [ ] Configuration tested
  ```bash
  sudo nginx -t
  ```
- [ ] Nginx enabled
  ```bash
  sudo systemctl enable nginx
  ```
- [ ] Nginx started
  ```bash
  sudo systemctl start nginx
  ```

---

## SSL/TLS Certificate Setup

### Let's Encrypt Certbot
- [ ] Web root directory created
  ```bash
  sudo mkdir -p /var/www/certbot
  ```
- [ ] Domain DNS verified (pointing to Elastic IP)
- [ ] SSL certificate obtained
  ```bash
  sudo certbot certonly --webroot \
    -w /var/www/certbot \
    -d your-domain.com \
    -d www.your-domain.com \
    --agree-tos --email your-email@example.com
  ```
- [ ] Certificate paths noted:
  - [ ] Full chain: `/etc/letsencrypt/live/your-domain.com/fullchain.pem`
  - [ ] Private key: `/etc/letsencrypt/live/your-domain.com/privkey.pem`
- [ ] Nginx config updated with certificate paths
  ```bash
  sudo nano /etc/nginx/sites-available/pharmacy
  # Update certificate paths
  ```
- [ ] Nginx config tested
  ```bash
  sudo nginx -t
  ```
- [ ] Nginx reloaded
  ```bash
  sudo systemctl reload nginx
  ```
- [ ] Auto-renewal enabled
  ```bash
  sudo systemctl enable certbot.timer
  sudo systemctl start certbot.timer
  ```

---

## Permissions & File Ownership

- [ ] Application directory ownership
  ```bash
  sudo chown -R ubuntu:ubuntu /home/ubuntu/pharmacy
  ```
- [ ] Application directory permissions
  ```bash
  sudo chmod -R 755 /home/ubuntu/pharmacy
  ```
- [ ] .env file permissions (readable only by app)
  ```bash
  sudo chmod 700 /home/ubuntu/pharmacy/.env
  ```
- [ ] Static files ownership (Nginx readable)
  ```bash
  sudo chown -R nobody:nogroup /home/ubuntu/pharmacy/staticfiles
  sudo chmod -R 755 /home/ubuntu/pharmacy/staticfiles
  ```
- [ ] Media files ownership (Nginx readable)
  ```bash
  sudo chown -R nobody:nogroup /home/ubuntu/pharmacy/media
  sudo chmod -R 755 /home/ubuntu/pharmacy/media
  ```

---

## Testing & Verification

### Service Status
- [ ] Gunicorn running
  ```bash
  sudo systemctl status gunicorn
  ```
- [ ] Nginx running
  ```bash
  sudo systemctl status nginx
  ```
- [ ] Port 8000 listening (Gunicorn)
  ```bash
  sudo lsof -i :8000
  ```
- [ ] Port 80/443 listening (Nginx)
  ```bash
  sudo lsof -i :80
  sudo lsof -i :443
  ```

### Application Functionality
- [ ] Homepage loads: `https://your-domain.com`
- [ ] Admin dashboard accessible: `https://your-domain.com/admin-dashboard/`
- [ ] API medicines endpoint works: `https://your-domain.com/api/medicines/`
- [ ] API doctors endpoint works: `https://your-domain.com/api/doctors/`
- [ ] Medicine search works: `https://your-domain.com/admin-dashboard/`
- [ ] Edit medicine functionality works
- [ ] Delete medicine functionality works
- [ ] Admin panel available: `https://your-domain.com/admin/`

### Security Verification
- [ ] HTTPS enforced (HTTP redirects)
- [ ] SSL certificate valid (no browser warnings)
- [ ] Security headers present
  ```bash
  curl -I https://your-domain.com
  # Look for: Strict-Transport-Security, X-Frame-Options, etc.
  ```
- [ ] DEBUG mode is OFF
  ```bash
  curl https://your-domain.com/nonexistent/
  # Should show generic 404, not DEBUG info
  ```

### Database Connection
- [ ] Can connect to RDS from EC2
  ```bash
  psql -h your-rds-endpoint -U pharmacy_user -d pharmacy_db
  ```
- [ ] Django migrations successful
  ```bash
  python3 manage.py showmigrations | grep -c "\[X\]"
  # Should show multiple applied migrations
  ```

### Logs Verification
- [ ] No errors in Gunicorn logs
  ```bash
  sudo journalctl -u gunicorn -n 50 | grep -i error
  # Should show minimal errors
  ```
- [ ] No 5xx errors in Nginx logs
  ```bash
  sudo tail -f /var/log/nginx/pharmacy_error.log
  # Should be clean or minimal errors during startup
  ```

---

## Post-Deployment

### Monitoring Setup
- [ ] CloudWatch monitoring enabled (optional)
- [ ] Log aggregation configured (optional)
- [ ] Health check monitoring enabled

### Backups Configuration
- [ ] RDS automated backups verified (enabled)
- [ ] Backup retention period: 7-30 days
- [ ] First manual backup created (optional)
  ```bash
  # From EC2:
  pg_dump -h your-rds-endpoint -U pharmacy_user pharmacy_db > backup.sql
  ```
- [ ] Backup storage location: `___________________`

### Security Hardening
- [ ] SSH key properly stored (chmod 400 .pem)
- [ ] .env file never committed to git
  ```bash
  echo ".env" >> .gitignore
  ```
- [ ] Firewall rules minimal (only needed ports)
- [ ] Default users removed/disabled
- [ ] Fail2ban installed (optional)

### Documentation
- [ ] Server IP noted: `___________________`
- [ ] RDS endpoint noted: `___________________`
- [ ] Domain name noted: `___________________`
- [ ] Database password stored in secure location
- [ ] SSH key stored securely
- [ ] Deployment procedure documented

---

## Troubleshooting (If Issues Occur)

### Application Won't Start
```bash
# Check logs
sudo journalctl -u gunicorn -n 100
sudo tail -f /var/log/nginx/pharmacy_error.log

# Check Django configuration
export DJANGO_SETTINGS_MODULE=Project.settings_production
python3 manage.py check

# Restart services
sudo systemctl restart gunicorn nginx
```

### Database Connection Issues
```bash
# Test connection
psql -h your-rds-endpoint -U pharmacy_user -d pharmacy_db

# Check security group (RDS should allow EC2)
# Check .env database credentials

# View Django database connection settings
python3 manage.py dbshell
```

### Static Files Not Loading
```bash
# Recollect static files
python3 manage.py collectstatic --noinput

# Check permissions
ls -la /home/ubuntu/pharmacy/staticfiles/

# Check Nginx serves them
curl -I https://your-domain.com/static/style.css
```

### SSL Certificate Issues
```bash
# Check certificate
sudo certbot certificates

# Manual renewal
sudo certbot renew --force-renewal

# Check auto-renewal
sudo systemctl status certbot.timer
```

---

## Rollback Plan
If deployment fails:
1. SSH into EC2
2. Stop affected service: `sudo systemctl stop gunicorn` or `sudo systemctl stop nginx`
3. Check logs for errors
4. Revert code if needed: `git checkout <previous-commit>`
5. Run migrations if database schema changed: `python3 manage.py migrate`
6. Restart service: `sudo systemctl start gunicorn`
7. Monitor logs closely

---

## Ongoing Maintenance

### Weekly
- [ ] Check application logs for errors
- [ ] Review monitoring/alerts
- [ ] Verify all services running: `sudo systemctl status gunicorn nginx`

### Monthly
- [ ] Update system packages: `sudo apt update && sudo apt upgrade`
- [ ] Review and rotate logs if needed
- [ ] Check SSL certificate expiration: `sudo certbot certificates`
- [ ] Backup database manually (in addition to RDS backups)

### Quarterly
- [ ] Security audit
- [ ] Performance review and optimization
- [ ] Update dependencies: `pip list --outdated`
- [ ] Test disaster recovery plan

---

## Sign-Off
- [ ] Deployment completed: _______________
- [ ] Verified by: _______________
- [ ] Date: _______________
- [ ] Production URL: https://_______________

---

**Notes & Issues Encountered:**
```
[Space for notes]


```

---

**Last Updated:** February 2026
**Template Version:** 1.0
