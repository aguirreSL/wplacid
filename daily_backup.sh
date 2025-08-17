#!/bin/bash
# Daily backup script for Railway
# This outputs backup to logs which can be captured by Railway's logging system

echo "🔄 Starting daily WPlacid backup - $(date)"

cd /app

# Run backup script (outputs to stdout/logs)
python backup_grid.py

echo "✅ Daily backup completed - $(date)"

log_message "🎨 Starting daily WPlacid backup..."

# Run the backup command
if python manage.py backup_grid; then
    log_message "✅ Backup completed successfully"
    
    # Clean up old backups
    find "$BACKUP_DIR" -name "wplacid_backup_*.json" -mtime +$KEEP_DAYS -delete
    log_message "🧹 Cleaned up backups older than $KEEP_DAYS days"
    
    # Optional: Upload to cloud storage (uncomment if needed)
    # aws s3 sync "$BACKUP_DIR" s3://your-backup-bucket/wplacid-backups/
    # log_message "☁️ Uploaded backups to cloud storage"
    
else
    log_message "❌ Backup failed!"
    exit 1
fi

log_message "🎯 Daily backup routine completed"
