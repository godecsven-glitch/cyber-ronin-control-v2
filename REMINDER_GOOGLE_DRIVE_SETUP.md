# 🔮 REMINDER: Google Drive Setup Instructions

> Saved on: 2026-02-26
> Reminder for: Enabling Google Drive cloud backup

---

## 📋 Setup Steps

### 1. Google Cloud Console
- Go to [https://console.cloud.google.com/](https://console.cloud.google.com/)

### 2. Create Project
- Create new project (or use existing)
- Enable **Google Drive API**
  - APIs & Services → Library → Search "Google Drive API" → Enable

### 3. Create Service Account
- APIs & Services → Credentials
- Click **"Create Credentials"** → **Service Account**
- Fill in details → Create

### 4. Download Key
- Go to Service Account → Keys tab
- Add Key → Create New Key → JSON
- Download the `.json` file

### 5. Save Credentials
```bash
# Create directory if needed
mkdir -p storage/credentials

# Move downloaded file
mv /path/to/downloaded-key.json storage/credentials/google-drive.json
```

### 6. Configure App
```bash
# Edit .env file
STORAGE_MODE=hybrid
GOOGLE_DRIVE_ENABLED=true
GOOGLE_DRIVE_CREDENTIALS_PATH=storage/credentials/google-drive.json
```

### 7. Connect via UI
- Visit: `http://localhost:8000/ui/storage-settings`
- Click: **"Connect Google Drive"**
- Or paste credentials JSON in the text area

### 8. Create Root Folder (optional)
- In the UI, click **"Create Folder"** 
- Or use your own folder ID:
```bash
GOOGLE_DRIVE_FOLDER_ID=your_folder_id_here
```

---

## ✅ Verify Setup

Check status at:
- UI: `/ui/storage-settings`
- API: `GET /api/v1/storage/google-drive/status`

You should see:
- ✅ Status: Connected
- ✅ Folder created
- ☁️ Documents showing cloud backup indicator

---

## 🔄 Storage Modes

| Mode | Use Case | Data Location |
|------|----------|---------------|
| `local` | Dev/self-hosted | Server only |
| `hybrid` | Production safety | Server + Google Drive |
| `google_drive` | Cloud-only | Google Drive only |

---

## 🆘 Troubleshooting

**"Google libraries not installed"**
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

**"Connection test failed"**
- Verify credentials JSON is valid
- Check that Google Drive API is enabled
- Ensure service account has Drive permissions

**"Files not syncing"**
- Check STORAGE_MODE is set to `hybrid`
- Visit storage-settings page and click "Sync All Pending"
- Check logs for sync errors

---

## 📁 Files Modified for This Feature

```
backend/storage/
├── __init__.py
├── base.py                    # Storage provider interface
├── local_storage.py           # Local filesystem storage
├── google_drive_storage.py    # Google Drive integration
├── google_drive_setup.py      # Setup utilities
├── manager.py                 # Storage manager (multi-provider)
└── sync_service.py            # Background sync service

api/routes/
├── storage_settings.py        # API endpoints for storage/sync
└── user_documents.py          # Updated with upload endpoint

templates/ui/
├── storage-settings.html      # Full setup & sync UI
└── documents.html             # Updated with sync indicators

static/js/
└── documents.js               # Updated with storage config

database/models.py             # Added storage_provider fields
```

---

## 🎯 Quick Commands

```bash
# Test connection
curl http://localhost:8000/api/v1/storage/google-drive/status

# Get sync stats
curl http://localhost:8000/api/v1/storage/sync/status

# Trigger sync all
curl -X POST http://localhost:8000/api/v1/storage/sync/all
```

---

*This file was auto-generated. You can delete it after setup is complete.*
