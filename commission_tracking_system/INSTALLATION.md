# Installation Guide - Agent Commission Tracking System

## Quick Start (Recommended)

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- 2GB free disk space
- Internet connection

### One-Command Installation

```bash
# Make start script executable
chmod +x start.sh

# Run the start script (installs dependencies and starts all services)
./start.sh
```

The script will:
1. Install all dependencies
2. Initialize the database
3. Start backend API on port 8000
4. Start frontend on port 8501
5. Start AI agent on port 8502

Access the application at: **http://localhost:8501**

Default login:
- Username: `admin`
- Password: `admin123`

## Manual Installation

### Step 1: Clone or Extract

```bash
# If using git
git clone <repository-url>
cd commission_tracking_system

# If using zip file
unzip commission_tracking_system.zip
cd commission_tracking_system
```

### Step 2: Install Backend

```bash
cd backend
pip install -r requirements.txt
```

### Step 3: Install Frontend

```bash
cd ../frontend
pip install -r requirements.txt
```

### Step 4: Install AI Agent

```bash
cd ../ai_agent
pip install -r requirements.txt
```

### Step 5: Configure Environment (Optional)

```bash
cd ..
cp .env.template .env
# Edit .env with your preferred text editor
nano .env  # or vim .env or code .env
```

### Step 6: Initialize Database

The database is automatically initialized when you first start the backend.

### Step 7: Start Services

**Terminal 1 - Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
streamlit run app.py --server.port 8501
```

**Terminal 3 - AI Agent (Optional):**
```bash
cd ai_agent
streamlit run code_quality_checker.py --server.port 8502
```

## Platform-Specific Instructions

### Windows

#### Using Command Prompt

```cmd
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload

:: In new command prompt
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

#### Using PowerShell

```powershell
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload

# In new PowerShell window
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

### macOS

```bash
# Install Python if needed
brew install python

# Follow manual installation steps above
```

### Linux (Ubuntu/Debian)

```bash
# Install Python if needed
sudo apt update
sudo apt install python3 python3-pip

# Follow manual installation steps above
```

## Docker Installation (Advanced)

### Using Docker Compose

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Virtual Environment (Recommended for Development)

### Create Virtual Environment

```bash
# Create venv
python -m venv venv

# Activate (Linux/macOS)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
pip install -r ai_agent/requirements.txt
```

## Database Setup

### SQLite (Default)

No additional setup required. Database file is created automatically at:
```
backend/commission_tracking.db
```

### PostgreSQL (Production)

1. Install PostgreSQL

2. Create database:
```sql
CREATE DATABASE commission_db;
CREATE USER commission_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE commission_db TO commission_user;
```

3. Update `.env`:
```
DATABASE_URL=postgresql://commission_user:your_password@localhost:5432/commission_db
```

4. Initialize tables:
```bash
cd backend
python -c "from app.database import init_db; init_db()"
```

## Verification

### Check Backend

```bash
curl http://localhost:8000/
# Should return: {"status":"healthy","message":"Agent Commission Tracking System API","version":"1.0.0"}
```

### Check API Documentation

Open browser: `http://localhost:8000/docs`

### Check Frontend

Open browser: `http://localhost:8501`

### Check AI Agent

Open browser: `http://localhost:8502`

## Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -ti:8000

# Kill process
kill -9 <PID>

# Or use different port
uvicorn app.main:app --port 8001
```

### Module Not Found Errors

```bash
# Ensure you're in the correct directory
cd backend  # for backend
cd frontend  # for frontend

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Database Errors

```bash
# Delete existing database and reinitialize
rm backend/commission_tracking.db
# Restart backend - database will be recreated
```

### Permission Errors (Linux/macOS)

```bash
# Make scripts executable
chmod +x start.sh stop.sh

# If pip install fails
pip install --user -r requirements.txt
```

### Python Version Issues

```bash
# Check Python version
python --version  # or python3 --version

# If version < 3.9 install newer version
# Ubuntu/Debian:
sudo apt install python3.9

# macOS:
brew install python@3.9
```

## Production Deployment

### Security Checklist

- [ ] Change default admin password
- [ ] Update SECRET_KEY in .env
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable HTTPS/SSL
- [ ] Set strong database passwords
- [ ] Restrict CORS origins
- [ ] Enable firewall rules
- [ ] Set up regular backups
- [ ] Configure log rotation
- [ ] Use reverse proxy (Nginx)

### Recommended Stack

```
Client → Nginx → Streamlit (Frontend)
         ↓
         Uvicorn/Gunicorn → FastAPI (Backend)
         ↓
         PostgreSQL (Database)
```

### Example Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Systemd Service (Linux)

Create `/etc/systemd/system/commission-backend.service`:

```ini
[Unit]
Description=Commission Tracking Backend
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/commission_tracking_system/backend
ExecStart=/usr/bin/python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable commission-backend
sudo systemctl start commission-backend
```

## Backup and Restore

### Backup Database (SQLite)

```bash
# Using SQLite command
sqlite3 backend/commission_tracking.db ".backup backup.db"

# Or simply copy file
cp backend/commission_tracking.db backups/commission_tracking_$(date +%Y%m%d).db
```

### Restore Database (SQLite)

```bash
cp backups/commission_tracking_20240101.db backend/commission_tracking.db
```

### Backup Database (PostgreSQL)

```bash
pg_dump commission_db > backup_$(date +%Y%m%d).sql
```

### Restore Database (PostgreSQL)

```bash
psql commission_db < backup_20240101.sql
```

## Upgrading

### Update Code

```bash
git pull origin main
# or extract new zip file
```

### Update Dependencies

```bash
cd backend && pip install -r requirements.txt --upgrade
cd ../frontend && pip install -r requirements.txt --upgrade
cd ../ai_agent && pip install -r requirements.txt --upgrade
```

### Migrate Database

```bash
# Backup first!
# Then run any migration scripts
python backend/migrations/migrate.py
```

## Performance Optimization

### Database

```bash
# SQLite - Vacuum regularly
sqlite3 backend/commission_tracking.db "VACUUM;"

# PostgreSQL - Analyze tables
psql -d commission_db -c "ANALYZE;"
```

### Application

```bash
# Use production ASGI server
pip install gunicorn
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

## Support

### Getting Help

1. Check this guide
2. Review User Manual in `docs/User_Manual.md`
3. Check API documentation at `/docs`
4. Review logs in `logs/` directory
5. Contact system administrator

### Reporting Issues

Include:
- Error messages
- Steps to reproduce
- System information (OS Python version)
- Log files

## Uninstallation

```bash
# Stop all services
./stop.sh

# Remove virtual environment (if used)
rm -rf venv

# Remove database (warning: deletes all data!)
rm backend/commission_tracking.db

# Remove logs
rm -rf logs

# Remove entire directory
cd ..
rm -rf commission_tracking_system
```

## Next Steps

1. Login with default credentials
2. Change admin password
3. Create agent accounts
4. Configure commission rules
5. Start creating policies
6. Review dashboards
7. Export sample reports

---

**Need Help?** Refer to the User Manual in `docs/User_Manual.md`
