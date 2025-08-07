#!/bin/bash

# Update system packages
sudo apt update
sudo apt upgrade -y

# Install Python dependencies
sudo apt install -y python3-pip python3-dev libpq-dev nginx

# Install supervisor for process management
sudo apt install -y supervisor

# Create project directory if it doesn't exist
PROJECT_DIR="/www/wwwroot/$(hostname)/face-recognition"
sudo mkdir -p $PROJECT_DIR
cd $PROJECT_DIR

# Create virtual environment
sudo python3 -m venv venv
source venv/bin/activate

# Upgrade pip and install wheel
pip install --upgrade pip
pip install wheel

# Install project dependencies
pip install -r requirements.txt
pip install uvicorn gunicorn

# Create necessary directories
sudo mkdir -p app/uploads/auth_logs
sudo mkdir -p app/uploads/profile_images
sudo mkdir -p app/logs

# Set proper permissions (www-data is the default web user in Ubuntu)
sudo chown -R www-data:www-data $PROJECT_DIR
sudo chmod -R 755 $PROJECT_DIR
sudo chmod -R 777 app/uploads
sudo chmod -R 777 app/logs

# Create supervisor configuration
sudo cat > /etc/supervisor/conf.d/face-recognition.conf << EOL
[program:face-recognition]
directory=/www/wwwroot/$(hostname)/face-recognition
command=/www/wwwroot/$(hostname)/face-recognition/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/face-recognition.err.log
stdout_logfile=/var/log/face-recognition.out.log
environment=PATH="/www/wwwroot/$(hostname)/face-recognition/venv/bin"
EOL

# Create Nginx configuration
sudo cat > /www/server/panel/vhost/nginx/face-recognition.conf << EOL
server {
    listen 80;
    server_name $(hostname);

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    location /static {
        alias /www/wwwroot/$(hostname)/face-recognition/static;
    }

    location /media {
        alias /www/wwwroot/$(hostname)/face-recognition/media;
    }
}
EOL

# Reload supervisor and nginx
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start face-recognition
sudo nginx -t && sudo nginx -s reload

echo "Deployment complete! Check the application at http://$(hostname)"
