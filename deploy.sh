#!/bin/bash

# AWS Deployment Setup Script for Pharmacy Application
# This script automates the initial setup on a fresh Ubuntu 22.04 EC2 instance
# Usage: chmod +x deploy.sh && ./deploy.sh

set -e  # Exit on error

echo "=========================================="
echo "Pharmacy App - AWS Deployment Setup"
echo "=========================================="

# ========================================
# Step 1: System Update and Package Installation
# ========================================
echo -e "\n[1/8] Updating system packages..."
sudo apt update
sudo apt upgrade -y

echo -e "[1/8] Installing required packages..."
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
    libpq-dev \
    jq

# ========================================
# Step 2: Create Application User
# ========================================
echo -e "\n[2/8] Creating application user..."
if ! id -u pharmacy > /dev/null 2>&1; then
    sudo useradd -m -s /bin/bash pharmacy
    echo "Created 'pharmacy' user"
else
    echo "'pharmacy' user already exists"
fi

# ========================================
# Step 3: Clone Repository
# ========================================
echo -e "\n[3/8] Setting up application directory..."
APP_DIR="/home/ubuntu/pharmacy"

# Skip if already cloned (for re-running script)
if [ ! -d "$APP_DIR" ]; then
    read -p "Enter your GitHub repository URL: " REPO_URL
    cd /home/ubuntu
    git clone "$REPO_URL" pharmacy
    echo "Repository cloned successfully"
else
    echo "Repository already exists at $APP_DIR"
    cd "$APP_DIR"
    git pull
fi

# ========================================
# Step 4: Create Virtual Environment
# ========================================
echo -e "\n[4/8] Setting up Python virtual environment..."
cd $APP_DIR

# Create venv if not exists
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi

# Activate and install packages
source venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

echo "Python packages installed"

# ========================================
# Step 5: Configure Environment Variables
# ========================================
echo -e "\n[5/8] Setting up environment configuration..."

if [ ! -f "$APP_DIR/.env" ]; then
    cp .env.example .env
    echo "Created .env file from template"
    echo ""
    echo "⚠️  IMPORTANT: Edit the .env file with your configuration:"
    echo "   sudo nano $APP_DIR/.env"
    echo ""
    echo "   Required settings:"
    echo "   - SECRET_KEY (generate with: python3 manage.py shell)"
    echo "   - ALLOWED_HOSTS (your domain)"
    echo "   - DB_NAME, DB_USER, DB_PASSWORD (RDS credentials)"
    echo "   - DB_HOST (RDS endpoint)"
    echo ""
    read -p "Press Enter after you've configured .env..."
else
    echo ".env file already exists"
fi

# ========================================
# Step 6: Database Migrations
# ========================================
echo -e "\n[6/8] Running database migrations..."

# Source .env for database config
if [ -f "$APP_DIR/.env" ]; then
    set -a
    source "$APP_DIR/.env"
    set +a
    
    export DJANGO_SETTINGS_MODULE=Project.settings_production
    
    # Run migrations
    echo "Running migrations..."
    python3 manage.py migrate
    
    # Collect static files
    echo "Collecting static files..."
    python3 manage.py collectstatic --noinput
    
    echo "Database setup complete"
else
    echo "⚠️  .env file not found. Skipping migrations."
    echo "Run migrations manually after configuring .env:"
    echo "   cd $APP_DIR"
    echo "   source venv/bin/activate"
    echo "   DJANGO_SETTINGS_MODULE=Project.settings_production python3 manage.py migrate"
fi

# ========================================
# Step 7: Configure Gunicorn
# ========================================
echo -e "\n[7/8] Configuring Gunicorn..."

# Create log directory
sudo mkdir -p /var/log/gunicorn
sudo chown -R www-data:www-data /var/log/gunicorn

# Copy systemd service file
if [ -f "$APP_DIR/gunicorn.service" ]; then
    sudo cp "$APP_DIR/gunicorn.service" /etc/systemd/system/
    
    # Update paths in the service file if needed
    sudo sed -i "s|/home/ubuntu/pharmacy|$APP_DIR|g" /etc/systemd/system/gunicorn.service
    
    sudo systemctl daemon-reload
    sudo systemctl enable gunicorn
    sudo systemctl start gunicorn
    
    echo "Gunicorn service installed and started"
    sleep 2
    sudo systemctl status gunicorn || echo "Check logs: sudo journalctl -u gunicorn -n 20"
else
    echo "⚠️  gunicorn.service file not found"
fi

# ========================================
# Step 8: Configure Nginx
# ========================================
echo -e "\n[8/8] Configuring Nginx..."

# Copy nginx config
if [ -f "$APP_DIR/nginx_config.conf" ]; then
    sudo cp "$APP_DIR/nginx_config.conf" /etc/nginx/sites-available/pharmacy
    
    # Remove default site
    sudo rm -f /etc/nginx/sites-enabled/default
    
    # Enable new site
    sudo ln -sf /etc/nginx/sites-available/pharmacy /etc/nginx/sites-enabled/
    
    # Test nginx config
    if sudo nginx -t; then
        sudo systemctl enable nginx
        sudo systemctl start nginx
        echo "Nginx configured and started"
    else
        echo "⚠️  Nginx configuration test failed. Check: sudo nginx -t"
    fi
else
    echo "⚠️  nginx_config.conf file not found"
fi

# ========================================
# Fix Permissions
# ========================================
echo -e "\nFixing file permissions..."
sudo chown -R ubuntu:ubuntu $APP_DIR
sudo chmod -R 755 $APP_DIR
sudo chmod 700 $APP_DIR/.env

# Allow Nginx to read static/media
sudo chown -R nobody:nogroup $APP_DIR/staticfiles 2>/dev/null || true
sudo chown -R nobody:nogroup $APP_DIR/media 2>/dev/null || true
sudo chmod -R 755 $APP_DIR/staticfiles 2>/dev/null || true
sudo chmod -R 755 $APP_DIR/media 2>/dev/null || true

# ========================================
# Final Steps
# ========================================
echo ""
echo "=========================================="
echo "✅ Deployment Setup Complete!"
echo "=========================================="
echo ""
echo "📋 Next Steps:"
echo ""
echo "1. Update your domain in Nginx:"
echo "   sudo nano /etc/nginx/sites-available/pharmacy"
echo "   Replace 'your-domain.com' with your actual domain"
echo ""
echo "2. Configure SSL certificate (Let's Encrypt):"
echo "   sudo certbot certonly --webroot -w /var/www/certbot -d your-domain.com -d www.your-domain.com"
echo "   Then update the certificate paths in Nginx config"
echo ""
echo "3. Reload Nginx:"
echo "   sudo systemctl reload nginx"
echo ""
echo "4. Point your domain DNS to:"
echo "   $(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)"
echo ""
echo "5. Verify services are running:"
echo "   sudo systemctl status gunicorn"
echo "   sudo systemctl status nginx"
echo ""
echo "6. Check application logs:"
echo "   sudo journalctl -u gunicorn -f"
echo "   sudo tail -f /var/log/nginx/pharmacy_error.log"
echo ""
echo "📚 For detailed instructions, see: $APP_DIR/AWS_DEPLOYMENT_GUIDE.md"
echo ""
