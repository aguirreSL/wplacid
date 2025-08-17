"""
Django management command for grid backup
Usage: python manage.py backup_grid [--restore backup.json]
"""

from django.core.management.base import BaseCommand
from django.conf import settings
import os
import json
import asyncio
from datetime import datetime, timezone
import redis.asyncio as aioredis

class Command(BaseCommand):
    help = 'Backup or restore the painted pixel grid'

    def add_arguments(self, parser):
        parser.add_argument(
            '--restore',
            type=str,
            help='Restore from backup file',
        )
        parser.add_argument(
            '--list',
            action='store_true',
            help='List available backups',
        )

    def handle(self, *args, **options):
        if options['list']:
            self.list_backups()
        elif options['restore']:
            asyncio.run(self.restore_grid(options['restore']))
        else:
            asyncio.run(self.backup_grid())

    async def backup_grid(self):
        """Create a complete backup of the painted grid"""
        self.stdout.write("🎨 Starting WPlacid Grid Backup...")
        
        try:
            redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
            r = aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
            
            # Get all pixel keys
            pixel_keys = await r.keys("pixel:*")
            self.stdout.write(f"📊 Found {len(pixel_keys)} painted pixels")
            
            # Get all user data
            user_keys = await r.keys("user:*")
            self.stdout.write(f"👥 Found {len(user_keys)} users")
            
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
            self.stdout.write("💾 Backing up pixels...")
            for key in pixel_keys:
                pixel_data = await r.hgetall(key)
                if pixel_data:
                    backup_data["pixels"][key] = pixel_data
            
            # Backup user data
            self.stdout.write("👤 Backing up user data...")
            for key in user_keys:
                user_data = await r.hgetall(key)
                if user_data:
                    backup_data["users"][key] = user_data
            
            # Create backup directory
            backup_dir = "backups"
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{backup_dir}/wplacid_backup_{timestamp}.json"
            
            # Save backup
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            
            # Get file size
            file_size = os.path.getsize(filename) / 1024  # KB
            
            self.stdout.write(
                self.style.SUCCESS(f"✅ Backup completed successfully!")
            )
            self.stdout.write(f"📁 File: {filename}")
            self.stdout.write(f"📊 Size: {file_size:.1f} KB")
            self.stdout.write(f"🎨 Pixels: {len(backup_data['pixels'])}")
            self.stdout.write(f"👥 Users: {len(backup_data['users'])}")
            
            await r.close()
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"❌ Backup failed: {e}")
            )

    async def restore_grid(self, backup_file):
        """Restore grid from backup file"""
        self.stdout.write(f"🔄 Starting restore from {backup_file}...")
        
        if not os.path.exists(backup_file):
            self.stdout.write(
                self.style.ERROR(f"❌ Backup file not found: {backup_file}")
            )
            return
        
        try:
            # Load backup data
            with open(backup_file, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            redis_url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379")
            r = aioredis.from_url(redis_url, encoding="utf-8", decode_responses=True)
            
            # Restore pixels
            pixel_count = 0
            self.stdout.write("🎨 Restoring pixels...")
            for key, pixel_data in backup_data["pixels"].items():
                await r.hset(key, mapping=pixel_data)
                pixel_count += 1
                if pixel_count % 1000 == 0:
                    self.stdout.write(f"   Restored {pixel_count} pixels...")
            
            # Restore users
            user_count = 0
            self.stdout.write("👤 Restoring users...")
            for key, user_data in backup_data["users"].items():
                await r.hset(key, mapping=user_data)
                user_count += 1
            
            self.stdout.write(
                self.style.SUCCESS(f"✅ Restore completed successfully!")
            )
            self.stdout.write(f"🎨 Restored {pixel_count} pixels")
            self.stdout.write(f"👥 Restored {user_count} users")
            self.stdout.write(f"📅 Backup date: {backup_data['metadata']['timestamp']}")
            
            await r.close()
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f"❌ Restore failed: {e}")
            )

    def list_backups(self):
        """List all available backups"""
        backup_dir = "backups"
        if not os.path.exists(backup_dir):
            self.stdout.write("📋 No backups directory found")
            return
        
        backups = []
        for filename in os.listdir(backup_dir):
            if filename.startswith("wplacid_backup_") and filename.endswith(".json"):
                filepath = os.path.join(backup_dir, filename)
                size = os.path.getsize(filepath) / 1024  # KB
                mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                backups.append({
                    "filename": filename,
                    "size_kb": size,
                    "created": mtime
                })
        
        backups.sort(key=lambda x: x["created"], reverse=True)
        
        self.stdout.write("📋 Available backups:")
        if not backups:
            self.stdout.write("   No backups found")
        else:
            for backup in backups:
                self.stdout.write(
                    f"   {backup['filename']} - {backup['size_kb']:.1f}KB - {backup['created'].strftime('%Y-%m-%d %H:%M:%S')}"
                )
