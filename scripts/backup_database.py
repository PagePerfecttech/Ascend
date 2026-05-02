#!/usr/bin/env python3
"""
Database Backup Script

This script creates backups of the Neon PostgreSQL database and optionally
uploads them to Cloudflare R2 or AWS S3.

Usage:
    python scripts/backup_database.py
    python scripts/backup_database.py --upload-r2
    python scripts/backup_database.py --upload-s3
    python scripts/backup_database.py --restore backup_20240101_120000.sql.gz

Environment Variables:
    DATABASE_URL: PostgreSQL connection string
    BACKUP_STORAGE_TYPE: r2, s3, or local
    R2_ACCOUNT_ID: Cloudflare R2 account ID
    R2_ACCESS_KEY_ID: Cloudflare R2 access key
    R2_SECRET_ACCESS_KEY: Cloudflare R2 secret key
    R2_BUCKET_NAME: Cloudflare R2 bucket name
    AWS_ACCESS_KEY_ID: AWS access key
    AWS_SECRET_ACCESS_KEY: AWS secret key
    AWS_S3_BUCKET: AWS S3 bucket name
    AWS_REGION: AWS region
"""

import os
import sys
import subprocess
import gzip
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional
import argparse

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")

def print_success(text: str):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")

def print_error(text: str):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")

def print_warning(text: str):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.RESET}")

def print_info(text: str):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.RESET}")

def get_database_url() -> str:
    """Get database URL from environment"""
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        print_error("DATABASE_URL environment variable not set")
        sys.exit(1)
    
    return database_url

def create_backup_directory() -> Path:
    """Create backup directory if it doesn't exist"""
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    return backup_dir

def create_backup(database_url: str, backup_dir: Path) -> Path:
    """Create database backup using pg_dump"""
    print_header("Creating Database Backup")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = backup_dir / f"backup_{timestamp}.sql"
    
    print_info(f"Backup file: {backup_file}")
    print_info("Running pg_dump...")
    
    try:
        # Run pg_dump
        with open(backup_file, 'w') as f:
            result = subprocess.run(
                ['pg_dump', database_url],
                stdout=f,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )
        
        print_success(f"Backup created: {backup_file}")
        
        # Get file size
        file_size = backup_file.stat().st_size
        file_size_mb = file_size / (1024 * 1024)
        print_info(f"Backup size: {file_size_mb:.2f} MB")
        
        return backup_file
        
    except subprocess.CalledProcessError as e:
        print_error(f"pg_dump failed: {e.stderr}")
        sys.exit(1)
    except FileNotFoundError:
        print_error("pg_dump not found. Please install PostgreSQL client tools.")
        sys.exit(1)

def compress_backup(backup_file: Path) -> Path:
    """Compress backup file using gzip"""
    print_header("Compressing Backup")
    
    compressed_file = Path(str(backup_file) + ".gz")
    
    print_info(f"Compressing {backup_file}...")
    
    try:
        with open(backup_file, 'rb') as f_in:
            with gzip.open(compressed_file, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        
        print_success(f"Backup compressed: {compressed_file}")
        
        # Get file sizes
        original_size = backup_file.stat().st_size / (1024 * 1024)
        compressed_size = compressed_file.stat().st_size / (1024 * 1024)
        compression_ratio = (1 - compressed_size / original_size) * 100
        
        print_info(f"Original size: {original_size:.2f} MB")
        print_info(f"Compressed size: {compressed_size:.2f} MB")
        print_info(f"Compression ratio: {compression_ratio:.1f}%")
        
        # Remove original file
        backup_file.unlink()
        print_info("Original file removed")
        
        return compressed_file
        
    except Exception as e:
        print_error(f"Compression failed: {e}")
        sys.exit(1)

def upload_to_r2(backup_file: Path) -> bool:
    """Upload backup to Cloudflare R2"""
    print_header("Uploading to Cloudflare R2")
    
    # Get R2 credentials
    account_id = os.getenv("R2_ACCOUNT_ID")
    access_key = os.getenv("R2_ACCESS_KEY_ID")
    secret_key = os.getenv("R2_SECRET_ACCESS_KEY")
    bucket_name = os.getenv("R2_BUCKET_NAME")
    
    if not all([account_id, access_key, secret_key, bucket_name]):
        print_error("R2 credentials not configured")
        return False
    
    try:
        # Install boto3 if not available
        try:
            import boto3
        except ImportError:
            print_info("Installing boto3...")
            subprocess.run(['pip', 'install', 'boto3'], check=True)
            import boto3
        
        # Create S3 client for R2
        s3_client = boto3.client(
            's3',
            endpoint_url=f'https://{account_id}.r2.cloudflarestorage.com',
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name='auto'
        )
        
        # Upload file
        print_info(f"Uploading {backup_file.name} to R2...")
        
        with open(backup_file, 'rb') as f:
            s3_client.upload_fileobj(
                f,
                bucket_name,
                f'backups/{backup_file.name}',
                ExtraArgs={'ContentType': 'application/gzip'}
            )
        
        print_success(f"Backup uploaded to R2: backups/{backup_file.name}")
        return True
        
    except Exception as e:
        print_error(f"R2 upload failed: {e}")
        return False

def upload_to_s3(backup_file: Path) -> bool:
    """Upload backup to AWS S3"""
    print_header("Uploading to AWS S3")
    
    # Get S3 credentials
    access_key = os.getenv("AWS_ACCESS_KEY_ID")
    secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    bucket_name = os.getenv("AWS_S3_BUCKET")
    region = os.getenv("AWS_REGION", "us-east-1")
    
    if not all([access_key, secret_key, bucket_name]):
        print_error("AWS S3 credentials not configured")
        return False
    
    try:
        # Install boto3 if not available
        try:
            import boto3
        except ImportError:
            print_info("Installing boto3...")
            subprocess.run(['pip', 'install', 'boto3'], check=True)
            import boto3
        
        # Create S3 client
        s3_client = boto3.client(
            's3',
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region
        )
        
        # Upload file
        print_info(f"Uploading {backup_file.name} to S3...")
        
        with open(backup_file, 'rb') as f:
            s3_client.upload_fileobj(
                f,
                bucket_name,
                f'backups/{backup_file.name}',
                ExtraArgs={'ContentType': 'application/gzip'}
            )
        
        print_success(f"Backup uploaded to S3: backups/{backup_file.name}")
        return True
        
    except Exception as e:
        print_error(f"S3 upload failed: {e}")
        return False

def restore_backup(backup_file: str, database_url: str) -> bool:
    """Restore database from backup"""
    print_header("Restoring Database from Backup")
    
    backup_path = Path(backup_file)
    
    if not backup_path.exists():
        print_error(f"Backup file not found: {backup_file}")
        return False
    
    print_warning("This will overwrite the current database!")
    response = input("Are you sure you want to continue? (yes/no): ")
    
    if response.lower() != 'yes':
        print_info("Restore cancelled")
        return False
    
    try:
        # Check if file is compressed
        if backup_file.endswith('.gz'):
            print_info("Decompressing backup...")
            with gzip.open(backup_file, 'rb') as f_in:
                with open(backup_file[:-3], 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)
            restore_file = backup_file[:-3]
        else:
            restore_file = backup_file
        
        # Restore database
        print_info(f"Restoring from {restore_file}...")
        
        with open(restore_file, 'r') as f:
            result = subprocess.run(
                ['psql', database_url],
                stdin=f,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )
        
        print_success("Database restored successfully")
        
        # Clean up decompressed file
        if backup_file.endswith('.gz'):
            Path(restore_file).unlink()
        
        return True
        
    except subprocess.CalledProcessError as e:
        print_error(f"Restore failed: {e.stderr}")
        return False
    except FileNotFoundError:
        print_error("psql not found. Please install PostgreSQL client tools.")
        return False

def list_backups(backup_dir: Path) -> None:
    """List available backups"""
    print_header("Available Backups")
    
    backups = sorted(backup_dir.glob("backup_*.sql.gz"))
    
    if not backups:
        print_info("No backups found")
        return
    
    for backup in backups:
        size = backup.stat().st_size / (1024 * 1024)
        mtime = datetime.fromtimestamp(backup.stat().st_mtime)
        print_info(f"{backup.name} ({size:.2f} MB) - {mtime.strftime('%Y-%m-%d %H:%M:%S')}")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Database Backup Script")
    parser.add_argument("--upload-r2", action="store_true", help="Upload backup to Cloudflare R2")
    parser.add_argument("--upload-s3", action="store_true", help="Upload backup to AWS S3")
    parser.add_argument("--restore", type=str, help="Restore from backup file")
    parser.add_argument("--list", action="store_true", help="List available backups")
    
    args = parser.parse_args()
    
    print(f"\n{Colors.BOLD}AI SEO Agent SaaS - Database Backup{Colors.RESET}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    database_url = get_database_url()
    backup_dir = create_backup_directory()
    
    # Handle restore
    if args.restore:
        success = restore_backup(args.restore, database_url)
        return 0 if success else 1
    
    # Handle list
    if args.list:
        list_backups(backup_dir)
        return 0
    
    # Create backup
    backup_file = create_backup(database_url, backup_dir)
    
    # Compress backup
    compressed_file = compress_backup(backup_file)
    
    # Upload backup
    if args.upload_r2:
        upload_to_r2(compressed_file)
    elif args.upload_s3:
        upload_to_s3(compressed_file)
    else:
        print_info("Backup saved locally. Use --upload-r2 or --upload-s3 to upload.")
    
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
