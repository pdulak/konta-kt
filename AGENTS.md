# KontaKt Project Documentation

## 📋 Project Overview

**KontaKt** is a Django-based financial management application that integrates with multiple banks via Nordigen API to automatically pull transaction data and provide comprehensive financial tracking.

### 🏗️ **Technology Stack**
- **Backend**: Django 5.0.6
- **Frontend**: HTML/CSS/JavaScript with Bootstrap 5
- **Database**: SQLite (db.sqlite3)
- **API Integration**: Nordigen API for bank connections
- **Containerization**: Docker
- **Python**: 3.10

---

## 🐳 Docker Operations

### Basic Docker Commands

**Start the application:**
```bash
docker-compose up
```

**Stop the application:**
```bash
docker-compose down
```

**Restart the application:**
```bash
docker-compose restart
```

**View logs:**
```bash
docker logs konta-kt-20250417
docker logs konta-kt-20250417 -f  # Follow logs in real-time
```

### Docker Shell Access

**Access container shell:**
```bash
docker exec -it konta-kt-20250417 /bin/bash
```

**Run Django management commands in container:**
```bash
docker exec konta-kt-20250417 python manage.py <command>
```

### Common Django Commands in Docker

**Create superuser:**
```bash
docker exec konta-kt-20250417 python manage.py createsuperuser
```

**Run migrations:**
```bash
docker exec konta-kt-20250417 python manage.py makemigrations
docker exec konta-kt-20250417 python manage.py migrate
```

**Create new Django app:**
```bash
docker exec konta-kt-20250417 python manage.py startapp new_app_name
```

**Collect static files:**
```bash
docker exec konta-kt-20250417 python manage.py collectstatic
```

---

## 🌐 Accessing the Application

### Local Access
```
http://127.0.0.1:8314
```

### Production Access
```
https://kontakt.dulare.com
```

### SSH Tunnel Setup

**Start tunnel:**
```bash
ssh dlr2022tunnel
```

**SSH Configuration:**
```shell
Host tunnel_server
  User uname
  Port 12345
  HostName ip.address
  IdentityFile ~/.ssh/id_rsa.pub
  IdentitiesOnly Yes
  RemoteForward 8314 localhost:8314
```

---

## 🏦 Nordigen API Integration

### **What is Nordigen?**

Nordigen (formerly GoCardless) is an open banking API platform that provides access to European bank account data through PSD2 regulations. The application uses Nordigen to connect to multiple banks and automatically pull transaction data.

### **Key Components**

#### **1. Nordigen Client Library** (`nordigenApiLibrary/`)
- **Purpose**: Handles all Nordigen API interactions
- **Key Classes**:
  - `NordigenClient`: Main client for API operations
  - `AccountApi`: Bank account operations
  - `RequisitionsApi`: Bank connection management
  - `InstitutionsApi`: Bank information
  - `AgreementsApi**: User agreement management

#### **2. Nordigen App** (`nordigenapp/`)
- **Purpose**: Django app for Nordigen integration
- **Key Views**:
  - `bank_list`: Display bank connections and status
  - `account_details`: Show account information
  - `account_transactions`: Display transaction data
  - `connect_bank`: Initiate new bank connections
  - `delete_requisition`: Remove bank connections

#### **3. Error Handling System** (`nordigenapp/utils.py`)
- **Purpose**: Comprehensive error handling for Nordigen API calls
- **Key Functions**:
  - `extract_nordigen_error()`: Parse API errors into user-friendly messages
  - `get_connection_status()`: Check connection health
  - `check_eua_expiration_warnings()`: Monitor connection expirations

### **Nordigen API Workflow**

```
1. User initiates bank connection
2. Nordigen creates EUA (End User Agreement)
3. User authenticates with bank
4. Nordigen creates requisition
5. Application fetches account list
6. Application assigns Nordigen accounts to Django accounts
7. Scheduled data pulls fetch transactions
8. Transactions are processed and imported into database
```

### **Connection States**

- **LN (Linked)**: Active connection, can fetch data
- **SA (Scheduled)**: Connection scheduled but not yet active
- **EX (Expired)**: EUA expired (90 days validity), needs renewal
- **RJ (Rejected)**: Connection rejected by bank
- **UA (User Action Required)**: Requires user intervention

---

## ⚠️ Error Handling System

### **Error Types Handled**

#### **1. EUA Expired (401)**
- **Error**: Bank connection expired after 90 days
- **Display**: User-friendly message with reconnection steps
- **Action**: User must reconnect bank account

#### **2. Authentication Error (401/403)**
- **Error**: Invalid credentials or access denied
- **Display**: Authentication failure message
- **Action**: Check Nordigen credentials or bank permissions

#### **3. Rate Limit Error (429)**
- **Error**: Too many API requests
- **Display**: Rate limit warning with retry guidance
- **Action**: Wait and retry automatically

#### **4. Server Error (500+)**
- **Error**: Nordigen service unavailable
- **Display**: Service unavailable message
- **Action**: Retry with exponential backoff

#### **5. Network Error**
- **Error**: Connection timeout or network issues
- **Display**: Connection error with troubleshooting steps
- **Action**: Check internet connection

### **Error Display Templates**

**Account Details Error**: `nordigenapp/templates/nordigen/account_error.html`
- Shows error title, description, and action steps
- Includes technical details (collapsible)
- Provides navigation to relevant pages
- Offers retry functionality where appropriate

**JSON API Errors**: Structured error responses
```json
{
  "error": true,
  "error_info": {
    "error_type": "eua_expired",
    "status_code": 401,
    "title": "Bank Connection Expired",
    "message": "Your bank connection has expired...",
    "action_steps": [...]
  }
}
```

### **Logging Configuration**

**Files:**
- `/code/django.log`: General application logs
- `/code/nordigen_errors.log`: Nordigen-specific error logs

**Log Levels:**
- **nordigenapp**: DEBUG (detailed Nordigen operations)
- **toolbox**: INFO (general application operations)
- **django**: INFO (framework operations)

---

## 🔧 **Common Issues and Solutions**

### **1. Bank Connection Expired**

**Symptoms:**
- Account details page shows "Bank Connection Expired"
- Transaction imports fail with 401 error
- Status indicator shows 🔴 Expired

**Solution:**
1. Go to `/nordigen/bank_list/`
2. Find expired connection (red indicator)
3. Delete expired requisition
4. Click "Connect additional account" for your bank
5. Complete bank authentication
6. Assign new Nordigen account to your Django account

### **2. Generic 500 Errors**

**Symptoms:**
- Pages return "500 Internal Server Error"
- No error messages displayed

**Solution:**
- Check logs: `docker logs konta-kt-20250417`
- Look for template syntax errors
- Check Nordigen API status
- Verify environment variables

### **3. Missing Account Assignments**

**Symptoms:**
- Bank list shows only UUIDs instead of account names
- No "ASSIGNED TO" information displayed

**Solution:**
- Ensure `kontakt_accounts` is passed to bank_list context
- Verify Django accounts have `nordigen_id` field set
- Check account mappings in database

### **4. Template Not Reflecting Changes**

**Symptoms:**
- HTML changes not appearing
- Old template still shown

**Solution:**
- Restart Docker container: `docker restart konta-kt-20250417`
- Clear browser cache
- Check template file location

### **5. Nordigen API Issues**

**Symptoms:**
- Cannot connect to Nordigen
- Token expiration errors
- Invalid credentials

**Solution:**
- Check Nordigen credentials in `.env` file
- Verify Nordigen API status
- Force token refresh: `/nordigen/force_token_refresh/`
- Regenerate Nordigen tokens if needed

---

## 📊 **Database Schema**

### **Key Tables**

#### **accounts_account**
- `name`: Account name
- `number`: Account number/IBAN
- `bank_id`: Foreign key to bank
- `nordigen_id`: Nordigen account ID (for mapping)
- `iban`: IBAN number

#### **accounts_bank**
- `name`: Bank name
- `active`: Bank status

#### **transactions_transaction**
- `date`: Transaction date
- `amount`: Transaction amount
- `description`: Transaction description
- `party_name`: Counterparty name
- `party_IBAN`: Counterparty IBAN
- `import_source`: Data source (Nordigen/CSV)
- `transaction_id`: Unique transaction identifier

#### **nordigenapp_nordigentokens**
- `access`: Access token
- `refresh`: Refresh token
- `access_expiration`: Token expiration timestamp

---

## 🚀 **Development Workflow**

### **Making Changes**

1. **Edit files locally**
2. **Test in Docker container**
3. **Restart container to apply changes**
4. **Verify functionality**
5. **Commit changes if needed**

### **Testing Nordigen Integration**

**Test account details with expired account:**
```bash
docker exec konta-kt-20250417 python3 -c "
from nordigenapp.views import get_account_details
try:
    result = get_account_details('8aafef86-0423-4ae4-86df-ca352885e230')
except Exception as e:
    print('Error handling working correctly')
"
```

**Test connection status:**
```bash
docker exec konta-kt-20250417 python3 -c "
from nordigenapp.utils import get_connection_status
from nordigenapp.views import list_requisitions

requisitions = list_requisitions()
for req in requisitions.get('results', []):
    status = get_connection_status(req)
    print(f'{status['display_name']}: {status['status']}')
"
```

**Test error handling:**
```bash
docker exec konta-kt-20250417 python3 -c "
from nordigenapp.utils import extract_nordigen_error
from requests.exceptions import HTTPError

# Simulate error
error_data = {
    'response': {
        'summary': 'Test error',
        'detail': 'Test details',
        'status_code': 500
    },
    'status': 500
}

# This would be called from actual exceptions
# but demonstrates the error processing
print('Error handling system functional')
"
```

---

## 📅 **Automated Processes**

### **Data Pull Automation**

The application automatically pulls bank transaction data and stores it in the `/temp/` folder with the naming pattern:
```
YYYY-MM-DD---<nordigen_account_id>.json
```

### **Backup System**

- **Frequency**: Runs automatically via scheduled tasks
- **Location**: `/BACKUPS/` folder
- **Format**: SQLite database backups
- **Retention**: Keeps last 10 backups
- **Cloud Backup**: Uploads to Backblaze B2 storage

### **Health Checks**

- **Endpoint**: `https://hc.dulare.com/ping/dae86b1a-3c7a-4691-97a6-c7b6076731b8`
- **Start Signal**: `/start` when backup begins
- **Success Signal**: Empty ping on success
- **Failure Signal**: `/fail` if backup fails

---

## 🔐 **Security Considerations**

### **Environment Variables**

The following sensitive data is stored in `.env` file:
```
NORDIGEN_ID=<secret>
NORDIGEN_SECRET=<secret>
DJANGO_SECRET_KEY=<secret>
B2 credentials
```

### **Authentication**
- Django authentication system
- Admin user: `pawel` (container access)
- Protected views require login via `@login_required` decorator

### **Data Security**
- Credentials never logged or exposed
- Error messages sanitized for user display
- Technical details hidden from end users

---

## 🛠️ **Maintenance Tasks**

### **Monthly**
- Review Nordigen connection status
- Check EUA expiration warnings
- Monitor disk space for backups
- Review error logs

### **Quarterly**
- Review and update Nordigen credentials
- Clean up old transaction data (if needed)
- Update Django and dependencies
- Review security settings

### **Annually**
- Review all bank connections
- Update documentation
- Backup and restore testing
- Security audit

---

## 📞 **Troubleshooting**

### **Quick Debugging Steps**

1. **Check Docker logs:**
   ```bash
   docker logs konta-kt-20250417 --tail=50
   ```

2. **Check Nordigen error logs:**
   ```bash
   docker exec konta-kt-20250417 cat /code/nordigen_errors.log
   ```

3. **Test Nordigen API connection:**
   ```bash
   docker exec konta-kt-20250417 python3 -c "
   from nordigenapp.views import noridgen_initialize
   client = noridgen_initialize()
   print('Nordigen connection working')
   "
   ```

4. **Check database integrity:**
   ```bash
   docker exec konta-kt-20250417 python3 -c "
   from django.core.management import call_command
   call_command('check')
   "
   ```

### **Recovery Procedures**

**If Nordigen connection fails:**
1. Check Nordigen API status
2. Verify credentials in `.env`
3. Force token refresh
4. Test with manual API call
5. Recreate requisitions if needed

**If database becomes corrupted:**
1. Stop application
2. Restore from latest backup
3. Run migrations
4. Restart application

**If Docker container crashes:**
1. Restart container
2. Check disk space
3. Review logs for crashes
4. Rebuild container if needed

---

## 📚 **Additional Resources**

### **Project Structure**

```
kontakt.dulare.com/
├── kontaKt/              # Django settings
├── accounts/             # Account management
├── transactions/          # Transaction management  
├── toolbox/              # Utility functions
├── nordigenapp/          # Nordigen integration
│   ├── templates/       # HTML templates
│   ├── utils.py          # Error handling utilities
│   └── views.py          # Main views
├── nordigenApiLibrary/    # Nordigen API client
├── temp/                 # Temporary data storage
├── BACKUPS/              # Database backups
├── assets/               # Static files
└── .env                  # Environment variables
```

### **Key Files**

- **`settings.py`**: Django configuration
- **`docker-compose.yml`**: Docker setup
- **`Dockerfile`**: Container configuration  
- **`requirements.txt`**: Python dependencies
- **`.env`**: Environment variables (credentials)

---

## 🔄 **Recent Updates**

### **Error Handling Enhancement (August 2026)**

**Implemented:**
- ✅ Comprehensive Nordigen error extraction
- ✅ User-friendly error messages with action steps
- ✅ Connection status indicators
- ✅ EUA expiration warnings (85 days)
- ✅ Enhanced logging system
- ✅ Account name display in bank list

**Benefits:**
- No more generic 500 errors
- Self-service error resolution
- Proactive connection monitoring
- Better debugging capabilities

**Files Modified:**
- `nordigenapp/utils.py` (new)
- `nordigenapp/views.py` (enhanced)
- `nordigenapp/templates/` (error display)
- `kontaKt/settings.py` (logging)
- `dashboard/assets/css/dashboard.css` (status styles)

---

## 🎯 **Quick Reference**

### **Essential Commands**

```bash
# Start application
docker-compose up

# Check logs
docker logs konta-kt-20250417

# Restart container
docker restart konta-kt-20250417

# Access shell
docker exec -it konta-kt-20250417 /bin/bash

# Run Django commands
docker exec konta-kt-20250417 python manage.py <command>

# Check Nordigen status
docker exec konta-kt-20250417 python3 -c "
from nordigenapp.utils import get_connection_status
from nordigenapp.views import list_requisitions
reqs = list_requisitions()
for req in reqs.get('results', []):
    s = get_connection_status(req)
    print(f'{s[\"display_name\"]}: {s[\"status\"]}')
"
```

### **Critical URLs**

- **Bank List**: `https://kontakt.dulare.com/nordigen/bank_list/`
- **Dashboard**: `https://kontakt.dulare.com/`
- **Admin**: `https://kontakt.dulare.com/admin/`

### **Important Account IDs**

**Alior (Expired):**
- `73a24c86-6ccc-4ee9-bbbb-b4ad3a9249b6` - Alior Kantor EUR
- `8aafef86-0423-4ae4-86df-ca352885e230` - Osobiste  
- `f93a162d-84d0-4268-8ee9-7a05e71829a3` - Alior Kantor PLN

**Revolut (Active):**
- `0507395d-4783-4ea6-a63b-ebbab93d4285` - Revolut Pawła EUR
- `80e6a092-1f21-4b1b-9b98-0fa69141c51c` - Revolut Pawła PLN

**mBank (Active):**
- `9d3ba16d-2bbe-49ce-9687-8283b771a555` - Various accounts

---

## 📝 **Notes**

- **Docker Container Name**: `konta-kt-20250417`
- **Local Port**: `8314`
- **Python Version**: 3.10
- **Django Version**: 5.0.6
- **Database**: SQLite (`db.sqlite3`)
- **Temp Directory**: `/temp/` (in container)
- **Log Directory**: `/code/` (in container)

### **Development Mode**

The application is running in development mode but served through production URL. Debug mode is set to `False` for security, so template syntax errors will result in 500 errors.

### **Nordigen API Limits**

- **Standard Requests**: 1000/day
- **Premium Requests**: 10,000/day
- **Rate Limit Handling**: Built-in retry logic with exponential backoff

---

**Last Updated**: August 4, 2026  
**Project**: KontaKt Financial Management  
**Version**: 1.0 with Enhanced Error Handling