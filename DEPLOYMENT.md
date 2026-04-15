# 🚀 RetinalAI - Deployment Guide

Complete guide for deploying RetinalAI to production on various cloud platforms.

---

## Table of Contents

1. [Heroku](#heroku) - Easiest option
2. [AWS EC2](#aws-ec2) - Most flexible
3. [DigitalOcean](#digitalocean) - Best value
4. [Google Cloud](#google-cloud) - Enterprise option
5. [Docker Deployment](#docker-deployment) - Container-based
6. [Nginx Configuration](#nginx-configuration) - Reverse proxy setup

---

## Heroku

### Advantages
- ✅ No server management
- ✅ Auto-scaling
- ✅ Integrated CI/CD
- ✅ Free tier available

### Disadvantages
- ❌ Limited to 512MB RAM (free tier)
- ❌ Slower performance
- ❌ More expensive at scale

### Setup (15 minutes)

#### 1. Install Heroku CLI

**macOS**:
```bash
brew tap heroku/brew && brew install heroku
```

**Windows**: Download from https://devcenter.heroku.com/articles/heroku-cli

**Linux**:
```bash
curl https://cli-assets.heroku.com/install.sh | sh
```

#### 2. Create Heroku App

```bash
# Login to Heroku
heroku login

# Create new app
heroku create your-retinal-ai-app

# Or use existing app
heroku apps:create --region us
```

#### 3. Add Buildpacks

```bash
# Add Python buildpack
heroku buildpacks:add heroku/python

# Add APT buildpack (for system libraries)
heroku buildpacks:add --index 1 heroku-buildpack-apt
```

#### 4. Create Aptfile (for system dependencies)

```bash
cat > Aptfile << EOF
libsm6
libxext6
libxrender-dev
libgomp1
EOF
```

#### 5. Create Procfile

```bash
cat > Procfile << EOF
web: gunicorn -w 4 -b 0.0.0.0:\$PORT app:app
EOF
```

#### 6. Set Environment Variables

```bash
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
heroku config:set MAX_FILE_SIZE_MB=16
```

#### 7. Deploy

```bash
# Add all files
git add .
git commit -m "Prepare for Heroku deployment"

# Deploy
git push heroku main

# Or push from master branch
git push heroku master
```

#### 8. View Logs

```bash
heroku logs --tail
```

#### 9. Open App

```bash
heroku open
# Or go to https://your-retinal-ai-app.herokuapp.com
```

---

## AWS EC2

### Advantages
- ✅ Flexible & powerful
- ✅ Free tier available (12 months)
- ✅ Easy to scale
- ✅ Good performance

### Disadvantages
- ❌ More configuration needed
- ❌ Need to manage server
- ❌ Security setup required

### Setup (30 minutes)

#### 1. Launch EC2 Instance

```
1. Go to AWS Console → EC2
2. Click "Launch Instance"
3. Select Ubuntu 20.04 LTS (Free tier eligible)
4. Choose instance type: t2.micro (free) or t2.small (recommended)
5. Configure security group:
   - Allow SSH (port 22)
   - Allow HTTP (port 80)
   - Allow HTTPS (port 443)
6. Create key pair (download .pem file)
7. Launch instance
```

#### 2. Connect via SSH

```bash
# Change permissions on key file
chmod 400 your-key.pem

# Connect to instance
ssh -i your-key.pem ubuntu@your-instance-public-ip

# Update system
sudo apt update && sudo apt upgrade -y
```

#### 3. Install Python & Dependencies

```bash
# Install Python 3.9
sudo apt install -y python3.9 python3.9-venv python3.9-dev
sudo apt install -y python3-pip

# Install system dependencies
sudo apt install -y build-essential libsm6 libxext6 libxrender-dev libgomp1
```

#### 4. Deploy Application

```bash
# Create app directory
mkdir -p /home/ubuntu/retinal-ai
cd /home/ubuntu/retinal-ai

# Clone/copy your application
# (Or use SCP to copy files)
# scp -i your-key.pem -r . ubuntu@instance-ip:/home/ubuntu/retinal-ai/

# Create virtual environment
python3.9 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 5. Install Gunicorn & Supervisor

```bash
# Install gunicorn
pip install gunicorn

# Install supervisor (process manager)
sudo apt install -y supervisor
```

#### 6. Configure Supervisor

```bash
# Create supervisor config
sudo nano /etc/supervisor/conf.d/retinal-ai.conf
```

Add the following:

```ini
[program:retinal-ai]
directory=/home/ubuntu/retinal-ai
command=/home/ubuntu/retinal-ai/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 app:app
user=ubuntu
autostart=true
autorestart=true
stdout_logfile=/home/ubuntu/retinal-ai/logs/gunicorn.log
stderr_logfile=/home/ubuntu/retinal-ai/logs/gunicorn-err.log
```

```bash
# Create logs directory
mkdir -p /home/ubuntu/retinal-ai/logs

# Update supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start retinal-ai
```

#### 7. Install & Configure Nginx

```bash
# Install Nginx
sudo apt install -y nginx

# Create Nginx config
sudo nano /etc/nginx/sites-available/retinal-ai
```

Add the following:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /home/ubuntu/retinal-ai/static/;
    }

    location /uploads/ {
        alias /home/ubuntu/retinal-ai/uploads/;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/retinal-ai /etc/nginx/sites-enabled/

# Test config
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

#### 8. Setup HTTPS with Let's Encrypt

```bash
# Install certbot
sudo apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

---

## DigitalOcean

### Advantages
- ✅ Simple & reliable
- ✅ Affordable ($5/month)
- ✅ Good documentation
- ✅ Easy app management

### Disadvantages
- ❌ Less flexibility than AWS
- ❌ Manual scaling required

### Setup (20 minutes)

#### 1. Create Droplet

```
1. Go to DigitalOcean Console
2. Click "Create" → "Droplets"
3. Choose: Ubuntu 20.04 LTS
4. Choose size: $5/month (1GB RAM) or $6/month (2GB RAM)
5. Add SSH key (or password)
6. Create droplet
```

#### 2. Initial Setup

```bash
# SSH into droplet
ssh root@your-droplet-ip

# Create new user (optional)
adduser webapp
usermod -aG sudo webapp
su - webapp

# Update system
sudo apt update && sudo apt upgrade -y
```

#### 3. Install DigitalOcean App Platform (Easiest)

Alternative to manual setup:

```
1. Push code to GitHub
2. Go to DigitalOcean Console
3. Click "Apps" → "Create App"
4. Connect GitHub repository
5. Configure build & run commands
6. Deploy
```

#### 4. Manual Setup (Similar to AWS EC2)

Follow AWS EC2 instructions above (steps 3-8).

---

## Google Cloud

### Advantages
- ✅ Powerful infrastructure
- ✅ Free credits available
- ✅ Good ML integration
- ✅ Easy scaling

### Disadvantages
- ❌ Complex setup
- ❌ Expensive without free tier

### Setup (30 minutes)

#### 1. Create Cloud Run Service

```bash
# Install Google Cloud CLI
# https://cloud.google.com/sdk/docs/install

# Login
gcloud auth login

# Create project
gcloud projects create retinal-ai
gcloud config set project retinal-ai

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable container.googleapis.com
```

#### 2. Build & Deploy with Cloud Run

```bash
# Build Docker image
gcloud builds submit --tag gcr.io/retinal-ai/retinal-ai-app

# Deploy to Cloud Run
gcloud run deploy retinal-ai \
  --image gcr.io/retinal-ai/retinal-ai-app \
  --platform managed \
  --region us-central1 \
  --memory 2Gi \
  --timeout 60 \
  --allow-unauthenticated
```

#### 3. Setup Custom Domain

```
1. Go to Cloud Run Console
2. Click service
3. "Manage Custom Domains"
4. Add domain
5. Follow DNS setup instructions
```

---

## Docker Deployment

### Using Docker Compose

#### 1. Build Image

```bash
docker-compose build
```

#### 2. Run Locally

```bash
docker-compose up
```

#### 3. Deploy to Docker Hub

```bash
# Login to Docker Hub
docker login

# Tag image
docker tag retinal-ai:latest your-username/retinal-ai:latest

# Push to registry
docker push your-username/retinal-ai:latest
```

#### 4. Deploy on Server with Docker

```bash
# On server with Docker installed
docker run -d \
  -p 80:5000 \
  -e FLASK_ENV=production \
  -e SECRET_KEY=your-secret-key \
  --restart unless-stopped \
  your-username/retinal-ai:latest
```

---

## Nginx Configuration

### Reverse Proxy Setup

```nginx
upstream retinal_ai {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}

server {
    listen 80;
    server_name retinal-ai.com www.retinal-ai.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name retinal-ai.com www.retinal-ai.com;

    # SSL certificates
    ssl_certificate /etc/letsencrypt/live/retinal-ai.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/retinal-ai.com/privkey.pem;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css text/javascript application/json;
    gzip_min_length 1000;

    # Proxy settings
    location / {
        proxy_pass http://retinal_ai;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_redirect off;

        # Timeouts for long-running predictions
        proxy_connect_timeout 10s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Health check
    location /health {
        access_log off;
        proxy_pass http://retinal_ai;
    }

    # Cache static files
    location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
        proxy_pass http://retinal_ai;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/m;
    location /api/ {
        limit_req zone=api_limit burst=20 nodelay;
        proxy_pass http://retinal_ai;
    }
}
```

---

## Monitoring & Logging

### CloudWatch (AWS)

```bash
# Install CloudWatch agent
sudo wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb

# Configure
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-config-wizard
```

### Datadog

```bash
# Install Datadog agent
DD_AGENT_MAJOR_VERSION=7 bash -c "$(curl -L https://install.datadoghq.com/scripts/install_script.sh)"

# Configure
sudo nano /etc/datadog-agent/datadog.yaml
```

### Log Rotation

```bash
# Create logrotate config
sudo nano /etc/logrotate.d/retinal-ai
```

Add:

```
/home/ubuntu/retinal-ai/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0600 ubuntu ubuntu
    sharedscripts
    postrotate
        supervisorctl restart retinal-ai > /dev/null
    endscript
}
```

---

## Security Checklist

- [ ] HTTPS enabled with SSL certificate
- [ ] Firewall configured (UFW on Linux)
- [ ] Fail2Ban installed for rate limiting
- [ ] Regular backups enabled
- [ ] Automatic security updates
- [ ] File permissions set correctly
- [ ] API authentication implemented
- [ ] CORS properly configured
- [ ] Request validation implemented
- [ ] Rate limiting configured
- [ ] Monitoring & alerts setup
- [ ] Database encryption (if used)
- [ ] Secrets management (not in code)
- [ ] Regular security audits

---

## Performance Optimization

### Database Optimization
- Add indexes on frequently queried fields
- Use connection pooling
- Cache expensive queries

### Application Optimization
```python
# Enable caching
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/upload', methods=['POST'])
@cache.cached(timeout=3600)
def api_upload():
    pass
```

### Server Optimization
```bash
# Increase file descriptors
ulimit -n 65536

# Tune kernel parameters
sysctl -w net.ipv4.tcp_max_syn_backlog=65536
sysctl -w net.ipv4.ip_local_port_range="1024 65535"
```

---

## Cost Comparison

| Platform | Free Tier | Basic Plan | Performance |
|----------|-----------|-----------|------------|
| **Heroku** | Yes (limited) | $7/month | Slow |
| **AWS EC2** | 12 months | $5/month | Good |
| **DigitalOcean** | None | $5/month | Good |
| **Google Cloud** | $300 credits | $10/month | Excellent |
| **Docker (own server)** | None | $5/month | Depends |

---

## Troubleshooting Deployments

### Issue: SSL Certificate Error
```bash
# Check certificate
sudo certbot certificates

# Renew manually
sudo certbot renew --force-renewal

# Check expiration
echo | openssl s_client -servername your-domain.com -connect your-domain.com:443 2>/dev/null | openssl x509 -noout -dates
```

### Issue: Application Crashes
```bash
# View logs
sudo journalctl -u retinal-ai -f

# Restart service
sudo supervisorctl restart retinal-ai

# Check status
sudo supervisorctl status
```

### Issue: High Memory Usage
```bash
# Reduce worker count in Gunicorn
gunicorn -w 2 -b 0.0.0.0:5000 app:app

# Or enable Gunicorn worker recycling
gunicorn --max-requests 1000 --max-requests-jitter 100
```

---

## Post-Deployment

### 1. Test Application
```bash
curl https://your-retinal-ai-app.com
# Should return HTML landing page
```

### 2. Test Upload
```bash
curl -X POST \
  -F "file=@test_image.jpg" \
  https://your-retinal-ai-app.com/api/upload
# Should return JSON with prediction
```

### 3. Monitor Performance
- Check server CPU/memory usage
- Review application logs
- Monitor response times
- Track error rates

### 4. Setup Backups
```bash
# Automated daily backups
0 2 * * * tar -czf /backups/retinal-ai-$(date +\%Y\%m\%d).tar.gz /home/ubuntu/retinal-ai/uploads/
```

---

## Scaling Guide

### When to Scale
- Response time exceeds 5 seconds
- Server CPU usage > 80%
- Memory usage > 85%
- Error rate increases

### How to Scale

**Vertical Scaling** (larger server):
- Upgrade instance type
- Add more RAM/CPU
- Faster storage

**Horizontal Scaling** (more servers):
- Setup load balancer
- Multiple app instances
- Database replication

---

**Deployment Guide v1.0**  
**Last Updated**: 2024
