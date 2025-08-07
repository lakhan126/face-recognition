# Deploying Face Recognition Application on aaPanel

## Prerequisites
1. A VPS with aaPanel installed
2. Domain name pointed to your VPS (if using domain)
3. PostgreSQL database (you're using Aiven, so that's already set up)

## Deployment Steps

### 1. Access aaPanel
1. Login to your aaPanel dashboard
2. Go to the "Website" section
3. Click "Add site"
4. Enter your domain name or IP address
5. Choose PHP version (even though we're not using PHP, this sets up the directory structure)
6. Create the website

### 2. Upload Application
1. In aaPanel, go to "File" manager
2. Navigate to `/www/wwwroot/your-domain/`
3. Create a new directory called `face-recognition`
4. Upload all project files to this directory
5. Make sure to keep your `.env` file secure with your database credentials

### 3. Set Up Python Environment
1. Open Terminal in aaPanel
2. Navigate to your project directory:
   ```bash
   cd /www/wwwroot/your-domain/face-recognition
   ```
3. Run the deployment script:
   ```bash
   chmod +x deploy.sh
   ./deploy.sh
   ```

### 4. Configure Proxy in aaPanel
1. Go back to aaPanel dashboard
2. Click on your website
3. Click "Proxy" tab
4. Add new proxy:
   - Name: face-recognition
   - Target URL: http://127.0.0.1:8000
   - Advanced: Enable websocket support if needed

### 5. SSL Setup (Optional but Recommended)
1. In aaPanel website management
2. Click "SSL"
3. Choose "Let's Encrypt" for free SSL
4. Follow the verification process

### 6. Verify Deployment
1. Access your domain/IP
2. The application should be running
3. Check logs at `app/logs/app.log` if issues occur

### Maintenance
- To restart the application:
  ```bash
  systemctl restart face-recognition
  ```
- To view logs:
  ```bash
  journalctl -u face-recognition
  ```
- To update the application:
  1. Pull new code
  2. Restart the service

### Important Notes
1. Make sure your firewall allows port 8000 if not using proxy
2. Keep your `.env` file secure and with correct permissions
3. Regularly backup your database and uploaded files
4. Monitor the application logs for any issues
