#!/usr/bin/env python3
"""
WPlacid Grid Backup Script - Railway Compatible
Creates backups of the painted pixel grid from Redis
Outputs to stdout for Railway logging or saves to temporary files

Usage:
    python backup_grid.py                    # Backup to stdout (Railway logs)
    python backup_grid.py --file             # Backup to file (temporary)
    python backup_grid.py --restore backup.json  # Restore from backup
"""

import os
import sys
import json
import asyncio
import argparse
from datetime import datetime, timezone
import redis.asyncio as aioredis

# Django setup
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

import django
django.setup()

class GridBackup:
    def __init__(self):
        self.redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
    
    async def get_redis_connection(self):
        """Get Redis connection"""
        return aioredis.from_url(self.redis_url, encoding="utf-8", decode_responses=True)
    
    async def create_backup_data(self):
        """Create backup data structure"""
        print("🎨 Starting WPlacid Grid Backup...", file=sys.stderr)
        
        try:
            r = await self.get_redis_connection()
            
            # Get all pixel keys
            pixel_keys = await r.keys("pixel:*")
            print(f"📊 Found {len(pixel_keys)} painted pixels", file=sys.stderr)
            
            # Get all user data
            user_keys = await r.keys("user:*")
            print(f"👥 Found {len(user_keys)} users", file=sys.stderr)
            
            backup_data = {
                "metadata": {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "version": "1.0",
                    "total_pixels": len(pixel_keys),
                    "total_users": len(user_keys)
                },
                "pixels": {},
                "users": {}
            }
            
            # Backup all pixels
            print("💾 Backing up pixels...", file=sys.stderr)
            for key in pixel_keys:
                pixel_data = await r.hgetall(key)
                if pixel_data:
                    backup_data["pixels"][key] = pixel_data
            
            # Backup user data
            print("👤 Backing up user data...", file=sys.stderr)
            for key in user_keys:
                user_data = await r.hgetall(key)
                if user_data:
                    backup_data["users"][key] = user_data
            
            await r.close()
            return backup_data
            
        except Exception as e:
            print(f"❌ Backup failed: {e}", file=sys.stderr)
            return None
    
    async def backup_to_stdout(self):
        """Create backup and output to stdout (for Railway logs)"""
        backup_data = await self.create_backup_data()
        if backup_data:
            print("=== WPLACID BACKUP START ===")
            print(json.dumps(backup_data, ensure_ascii=False))
            print("=== WPLACID BACKUP END ===")
            print(f"✅ Backup completed - {len(backup_data['pixels'])} pixels, {len(backup_data['users'])} users", file=sys.stderr)
            return True
        return False
    
    async def backup_to_file(self):
        """Create backup and save to temporary file"""
        backup_data = await self.create_backup_data()
        if backup_data:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"/tmp/wplacid_backup_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            
            file_size = os.path.getsize(filename) / 1024  # KB
            print(f"✅ Backup saved to {filename}", file=sys.stderr)
            print(f"📊 Size: {file_size:.1f} KB", file=sys.stderr)
            return filename
        return None
    
    async def restore_from_data(self, backup_data):
        """Restore grid from backup data"""
        print("🔄 Starting restore...", file=sys.stderr)
        
        try:
            r = await self.get_redis_connection()
            
            # Restore pixels
            pixel_count = 0
            print("🎨 Restoring pixels...", file=sys.stderr)
            for key, pixel_data in backup_data["pixels"].items():
                await r.hset(key, mapping=pixel_data)
                pixel_count += 1
                if pixel_count % 1000 == 0:
                    print(f"   Restored {pixel_count} pixels...", file=sys.stderr)
            
            # Restore users
            user_count = 0
            print("👤 Restoring users...", file=sys.stderr)
            for key, user_data in backup_data["users"].items():
                await r.hset(key, mapping=user_data)
                user_count += 1
            
            print(f"✅ Restore completed!", file=sys.stderr)
            print(f"🎨 Restored {pixel_count} pixels", file=sys.stderr)
            print(f"👥 Restored {user_count} users", file=sys.stderr)
            
            await r.close()
            return True
            
        except Exception as e:
            print(f"❌ Restore failed: {e}", file=sys.stderr)
            return False
    
    async def restore_from_file(self, backup_file):
        """Restore grid from backup file"""
        if not os.path.exists(backup_file):
            print(f"❌ Backup file not found: {backup_file}", file=sys.stderr)
            return False
        
        try:
            with open(backup_file, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            return await self.restore_from_data(backup_data)
            
        except Exception as e:
            print(f"❌ Failed to load backup file: {e}", file=sys.stderr)
            return False

async def main():
    parser = argparse.ArgumentParser(description='WPlacid Grid Backup Tool - Railway Compatible')
    parser.add_argument('--file', action='store_true', help='Save backup to file (temporary)')
    parser.add_argument('--restore', help='Restore from backup file')
    
    args = parser.parse_args()
    
    backup_tool = GridBackup()
    
    if args.restore:
        success = await backup_tool.restore_from_file(args.restore)
        sys.exit(0 if success else 1)
    elif args.file:
        filename = await backup_tool.backup_to_file()
        sys.exit(0 if filename else 1)
    else:
        # Default: backup to stdout (for Railway logs)
        success = await backup_tool.backup_to_stdout()
        sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
