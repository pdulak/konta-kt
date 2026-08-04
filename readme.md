# KontaKt Project

## 🚀 Quick Start

**Local Access:** `http://127.0.0.1:8314`  
**Production Access:** `https://kontakt.dulare.com`

**Start app:** `docker-compose up`  
**Start tunnel:** `ssh dlr2022tunnel`

## 📚 **Complete Documentation**

For comprehensive project documentation, see: **[.docs/PROJECT_MEMORY.md](.docs/PROJECT_MEMORY.md)**

This includes:
- Complete Docker usage guide
- Nordigen API integration details
- Error handling system documentation
- Troubleshooting procedures
- Development workflows
- Common issues and solutions

## 🛠️ **Quick Reference**

### **Docker Shell Access**
```bash
docker exec -it konta-kt-20250417 /bin/bash
```

### **Run Django Commands**
```bash
docker exec konta-kt-20250417 python manage.py <command>
```

### **View Logs**
```bash
docker logs konta-kt-20250417
docker logs konta-kt-20250417 -f  # Follow logs
```

### **Common Commands**

**Create superuser:**
```bash
docker exec konta-kt-20250417 python manage.py createsuperuser
```

**Run migrations:**
```bash
docker exec konta-kt-20250417 python manage.py makemigrations
docker exec konta-kt-20250417 python manage.py migrate
```

**Create new app:**
```bash
docker exec konta-kt-20250417 python manage.py startapp new_app_name
```

### **Project Structure**

**Main Components:**
- `nordigenapp/` - Bank integration with error handling
- `accounts/` - Account management  
- `transactions/` - Transaction processing
- `toolbox/` - Utility functions
- `nordigenApiLibrary/` - Nordigen API client

**Data Storage:**
- `db.sqlite3` - Main database
- `/temp/` - Temporary JSON files from Nordigen
- `/BACKUPS/` - Database backups

**Error Handling:**
- `nordigenapp/utils.py` - Error processing utilities
- `nordigenapp/templates/nordigen/account_error.html` - Error display
- `/code/nordigen_errors.log` - Nordigen error logs
- `/code/django.log` - Application logs

---

## 📋 **Original Quick Reference**

### **Work in Docker shell:**

```bash
docker exec -it konta-kt /bin/bash
python manage.py startapp new_app_name
# Add to settings.py INSTALLED_APPS
```

### **Go to the Docker image:**
```bash
docker exec -it konta-kt-20250417 bash
python manage.py createsuperuser
python manage.py makemigrations regions
python manage.py makemigrations 
python manage.py migrate
```

### **Shell scripts:**

**run-kontakt:**
```bash
ssh -f -N -T -M tunnel_server
cd /projects/konta-kt/
docker-compose up
ssh -T -O "exit" tunnel_server
```

**SSH config:**
```bash
Host tunnel_server
  User uname
  Port 12345
  HostName ip.address
  IdentityFile ~/.ssh/id_rsa.pub
  IdentitiesOnly Yes
  RemoteForward 8314 localhost:8314
```

---

## ⚠️ **Important Notes**

### **Nordigen Integration**
- Banks connect via Nordigen API (90-day EUA validity)
- Expired connections need manual renewal
- Check `/nordigen/bank_list/` for connection status
- Error messages guide users through reconnection

### **Error Handling**
- No more generic 500 errors
- User-friendly error messages with action steps
- Connection status indicators (🟢 Active, 🔴 Expired)
- EUA expiration warnings at 85 days

### **Backup System**
- Automatic daily backups to `/BACKUPS/`
- Cloud sync to Backblaze B2
- Keeps last 10 backups
- Health checks at `https://hc.dulare.com/ping/dae86b1a-3c7a-4691-97a6-c7b6076731b8`

---

**For detailed information, see [PROJECT_MEMORY.md](.docs/PROJECT_MEMORY.md)**
python manage.py makemigrations regions     # models in regions app
python manage.py makemigrations             # <- all models
```

Execute migrations:

`python manage.py migrate`

---

Shell scripts:

`run-kontakt`
```shell
#!/bin/bash
echo "Starting SSH Tunnel"
ssh -f -N -T -M tunnel_server

echo "Starting KontaKt"
cd /projects/konta-kt/
docker-compose up

echo "Closing SSH Tunnel"
ssh -T -O "exit" tunnel_server
```

`ssh config`
```shell
Host tunnel_server
  User uname
  Port 12345
  HostName ip.address
  IdentityFile ~/.ssh/id_rsa.pub
  IdentitiesOnly Yes
  RemoteForward 8314 localhost:8314
```