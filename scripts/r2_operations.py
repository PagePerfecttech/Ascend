#!/usr/bin/env python3
"""
Cloudflare R2 Storage Operations Script

This script provides utilities for interacting with Cloudflare R2 storage,
including upload, download, delete, and lifecycle management operations.

Usage:
    python scripts/r2_operations.py --help
    python scripts/r2_operations.py upload --file path/to/file --key storage/key
    python scripts/r2_operations.py download --key storage/key --output path/to/file
    python scripts/r2_operations.py list --prefix content/
    python scripts/r2_operations.py delete --key storage/key
    python scripts/r2_operations.py test-connection
"""

import os
import sys
import argparse
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


class R2Storage:
    """Cloudflare R2 Storage client with S3-compatible API"""
    
    def __init__(self):
        """Initialize R2 storage client"""
        self.account_id = os.getenv('R2_ACCOUNT_ID')
        self.access_key_id = os.getenv('R2_ACCESS_KEY_ID')
        self.secret_access_key = os.getenv('R2_SECRET_ACCESS_KEY')
        self.bucket_name = os.getenv('R2_BUCKET_NAME', 'aiseo')
        self.endpoint_url = os.getenv('R2_ENDPOINT')
        self.cdn_domain = os.getenv('R2_CUSTOM_DOMAIN')
        self.region = os.getenv('R2_REGION', 'auto')
        
        # Validate configuration
        if not all([self.account_id, self.access_key_id, self.secret_access_key]):
            raise ValueError(
                "Missing R2 credentials. Please set R2_ACCOUNT_ID, "
                "R2_ACCESS_KEY_ID, and R2_SECRET_ACCESS_KEY in .env"
            )
        
        # Initialize S3 client
        self.s3_client = boto3.client(
            's3',
            endpoint_url=self.endpoint_url,
            aws_access_key_id=self.access_key_id,
            aws_secret_access_key=self.secret_access_key,
            region_name=self.region,
            config=Config(
                retries={'max_attempts': 3},
                connect_timeout=5,
                read_timeout=60,
                max_pool_connections=10
            )
        )
        
        logger.info(f"R2 Storage initialized: {self.bucket_name}")
    
    def test_connection(self) -> bool:
        """Test connection to R2"""
        try:
            logger.info("Testing R2 connection...")
            
            # Test 1: List buckets
            response = self.s3_client.list_buckets()
            buckets = [b['Name'] for b in response['Buckets']]
            logger.info(f"✓ Successfully listed buckets: {buckets}")
            
            # Test 2: Check bucket exists
            if self.bucket_name not in buckets:
                logger.error(f"✗ Bucket '{self.bucket_name}' not found")
                return False
            logger.info(f"✓ Bucket '{self.bucket_name}' exists")
            
            # Test 3: List objects in bucket
            response = self.s3_client.list_objects_v2(Bucket=self.bucket_name)
            object_count = response.get('KeyCount', 0)
            logger.info(f"✓ Bucket contains {object_count} objects")
            
            # Test 4: Get bucket location
            response = self.s3_client.get_bucket_location(Bucket=self.bucket_name)
            location = response.get('LocationConstraint', 'unknown')
            logger.info(f"✓ Bucket location: {location}")
            
            # Test 5: Get bucket versioning
            response = self.s3_client.get_bucket_versioning(Bucket=self.bucket_name)
            versioning = response.get('Status', 'Not set')
            logger.info(f"✓ Bucket versioning: {versioning}")
            
            logger.info("✓ All connection tests passed!")
            return True
            
        except ClientError as e:
            logger.error(f"✗ Connection test failed: {e}")
            return False
        except Exception as e:
            logger.error(f"✗ Unexpected error: {e}")
            return False
    
    def upload_file(
        self,
        file_path: str,
        key: str,
        content_type: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None
    ) -> Optional[str]:
        """
        Upload file to R2
        
        Args:
            file_path: Local file path
            key: S3 key (path in bucket)
            content_type: MIME type (auto-detected if not provided)
            metadata: Custom metadata
        
        Returns:
            Public URL if successful, None otherwise
        """
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                logger.error(f"File not found: {file_path}")
                return None
            
            file_size = file_path.stat().st_size
            logger.info(f"Uploading {file_path.name} ({file_size} bytes) to {key}...")
            
            # Determine content type
            if not content_type:
                content_type = self._get_content_type(key)
            
            # Prepare extra args
            extra_args = {'ContentType': content_type}
            if metadata:
                extra_args['Metadata'] = metadata
            
            # Upload file
            self.s3_client.upload_file(
                str(file_path),
                self.bucket_name,
                key,
                ExtraArgs=extra_args
            )
            
            # Get public URL
            public_url = self.get_file_url(key)
            logger.info(f"✓ File uploaded successfully: {public_url}")
            
            return public_url
            
        except ClientError as e:
            logger.error(f"✗ Upload failed: {e}")
            return None
        except Exception as e:
            logger.error(f"✗ Unexpected error: {e}")
            return None
    
    def download_file(self, key: str, file_path: str) -> bool:
        """
        Download file from R2
        
        Args:
            key: S3 key (path in bucket)
            file_path: Local file path to save to
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Downloading {key} to {file_path}...")
            
            # Create parent directory if needed
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Download file
            self.s3_client.download_file(self.bucket_name, key, file_path)
            
            file_size = Path(file_path).stat().st_size
            logger.info(f"✓ File downloaded successfully ({file_size} bytes)")
            
            return True
            
        except ClientError as e:
            logger.error(f"✗ Download failed: {e}")
            return False
        except Exception as e:
            logger.error(f"✗ Unexpected error: {e}")
            return False
    
    def delete_file(self, key: str) -> bool:
        """
        Delete file from R2
        
        Args:
            key: S3 key (path in bucket)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Deleting {key}...")
            
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=key)
            
            logger.info(f"✓ File deleted successfully")
            return True
            
        except ClientError as e:
            logger.error(f"✗ Delete failed: {e}")
            return False
        except Exception as e:
            logger.error(f"✗ Unexpected error: {e}")
            return False
    
    def list_files(self, prefix: str = '', recursive: bool = True) -> List[Dict[str, Any]]:
        """
        List files in R2
        
        Args:
            prefix: Filter by prefix
            recursive: Include subdirectories
        
        Returns:
            List of file objects with metadata
        """
        try:
            logger.info(f"Listing files with prefix '{prefix}'...")
            
            files = []
            paginator = self.s3_client.get_paginator('list_objects_v2')
            
            pages = paginator.paginate(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            for page in pages:
                for obj in page.get('Contents', []):
                    files.append({
                        'key': obj['Key'],
                        'size': obj['Size'],
                        'modified': obj['LastModified'].isoformat(),
                        'etag': obj['ETag'],
                        'storage_class': obj.get('StorageClass', 'STANDARD')
                    })
            
            logger.info(f"✓ Found {len(files)} files")
            return files
            
        except ClientError as e:
            logger.error(f"✗ List failed: {e}")
            return []
        except Exception as e:
            logger.error(f"✗ Unexpected error: {e}")
            return []
    
    def get_file_url(self, key: str) -> str:
        """Get public URL for file"""
        if self.cdn_domain:
            return f"https://{self.cdn_domain}/{key}"
        else:
            return f"{self.endpoint_url}/{self.bucket_name}/{key}"
    
    def get_bucket_stats(self) -> Optional[Dict[str, Any]]:
        """Get bucket statistics"""
        try:
            logger.info("Fetching bucket statistics...")
            
            # Get bucket location
            location_response = self.s3_client.get_bucket_location(
                Bucket=self.bucket_name
            )
            
            # Get bucket versioning
            versioning_response = self.s3_client.get_bucket_versioning(
                Bucket=self.bucket_name
            )
            
            # List all objects to calculate stats
            total_size = 0
            object_count = 0
            
            paginator = self.s3_client.get_paginator('list_objects_v2')
            pages = paginator.paginate(Bucket=self.bucket_name)
            
            for page in pages:
                for obj in page.get('Contents', []):
                    total_size += obj['Size']
                    object_count += 1
            
            stats = {
                'bucket_name': self.bucket_name,
                'location': location_response.get('LocationConstraint', 'unknown'),
                'versioning': versioning_response.get('Status', 'Not set'),
                'object_count': object_count,
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'total_size_gb': round(total_size / (1024 * 1024 * 1024), 2)
            }
            
            logger.info(f"✓ Bucket statistics retrieved")
            return stats
            
        except ClientError as e:
            logger.error(f"✗ Failed to get bucket stats: {e}")
            return None
        except Exception as e:
            logger.error(f"✗ Unexpected error: {e}")
            return None
    
    def create_folder(self, folder_path: str) -> bool:
        """
        Create a folder (prefix) in R2
        
        Args:
            folder_path: Folder path (e.g., 'content/', 'analytics/')
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure folder path ends with /
            if not folder_path.endswith('/'):
                folder_path += '/'
            
            logger.info(f"Creating folder '{folder_path}'...")
            
            # Upload empty object to create folder
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=folder_path,
                Body=b''
            )
            
            logger.info(f"✓ Folder created successfully")
            return True
            
        except ClientError as e:
            logger.error(f"✗ Failed to create folder: {e}")
            return False
        except Exception as e:
            logger.error(f"✗ Unexpected error: {e}")
            return False
    
    def delete_folder(self, folder_path: str) -> bool:
        """
        Delete a folder and all its contents
        
        Args:
            folder_path: Folder path (e.g., 'content/')
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure folder path ends with /
            if not folder_path.endswith('/'):
                folder_path += '/'
            
            logger.info(f"Deleting folder '{folder_path}' and all contents...")
            
            # List all objects in folder
            files = self.list_files(prefix=folder_path)
            
            if not files:
                logger.info(f"Folder is empty")
                return True
            
            # Delete all objects
            for file_obj in files:
                self.s3_client.delete_object(
                    Bucket=self.bucket_name,
                    Key=file_obj['key']
                )
            
            logger.info(f"✓ Folder deleted successfully ({len(files)} files removed)")
            return True
            
        except ClientError as e:
            logger.error(f"✗ Failed to delete folder: {e}")
            return False
        except Exception as e:
            logger.error(f"✗ Unexpected error: {e}")
            return False
    
    def _get_content_type(self, key: str) -> str:
        """Determine content type from file extension"""
        ext = key.split('.')[-1].lower()
        content_types = {
            'pdf': 'application/pdf',
            'txt': 'text/plain',
            'json': 'application/json',
            'csv': 'text/csv',
            'xml': 'application/xml',
            'html': 'text/html',
            'css': 'text/css',
            'js': 'application/javascript',
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'gif': 'image/gif',
            'webp': 'image/webp',
            'svg': 'image/svg+xml',
            'mp4': 'video/mp4',
            'webm': 'video/webm',
            'mp3': 'audio/mpeg',
            'wav': 'audio/wav',
            'zip': 'application/zip',
            'gz': 'application/gzip',
            'tar': 'application/x-tar'
        }
        return content_types.get(ext, 'application/octet-stream')


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Cloudflare R2 Storage Operations',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test connection
  python scripts/r2_operations.py test-connection
  
  # Upload file
  python scripts/r2_operations.py upload --file path/to/file --key storage/key
  
  # Download file
  python scripts/r2_operations.py download --key storage/key --output path/to/file
  
  # List files
  python scripts/r2_operations.py list --prefix content/
  
  # Delete file
  python scripts/r2_operations.py delete --key storage/key
  
  # Get bucket stats
  python scripts/r2_operations.py stats
  
  # Create folder
  python scripts/r2_operations.py create-folder --path content/
  
  # Delete folder
  python scripts/r2_operations.py delete-folder --path content/
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Test connection command
    subparsers.add_parser('test-connection', help='Test R2 connection')
    
    # Upload command
    upload_parser = subparsers.add_parser('upload', help='Upload file to R2')
    upload_parser.add_argument('--file', required=True, help='Local file path')
    upload_parser.add_argument('--key', required=True, help='S3 key (path in bucket)')
    upload_parser.add_argument('--content-type', help='MIME type')
    
    # Download command
    download_parser = subparsers.add_parser('download', help='Download file from R2')
    download_parser.add_argument('--key', required=True, help='S3 key')
    download_parser.add_argument('--output', required=True, help='Output file path')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List files in R2')
    list_parser.add_argument('--prefix', default='', help='Filter by prefix')
    list_parser.add_argument('--json', action='store_true', help='Output as JSON')
    
    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete file from R2')
    delete_parser.add_argument('--key', required=True, help='S3 key')
    
    # Stats command
    subparsers.add_parser('stats', help='Get bucket statistics')
    
    # Create folder command
    create_folder_parser = subparsers.add_parser('create-folder', help='Create folder in R2')
    create_folder_parser.add_argument('--path', required=True, help='Folder path')
    
    # Delete folder command
    delete_folder_parser = subparsers.add_parser('delete-folder', help='Delete folder from R2')
    delete_folder_parser.add_argument('--path', required=True, help='Folder path')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    try:
        # Initialize R2 storage
        storage = R2Storage()
        
        # Execute command
        if args.command == 'test-connection':
            success = storage.test_connection()
            return 0 if success else 1
        
        elif args.command == 'upload':
            url = storage.upload_file(args.file, args.key, args.content_type)
            return 0 if url else 1
        
        elif args.command == 'download':
            success = storage.download_file(args.key, args.output)
            return 0 if success else 1
        
        elif args.command == 'list':
            files = storage.list_files(args.prefix)
            if args.json:
                print(json.dumps(files, indent=2))
            else:
                for file_obj in files:
                    print(f"{file_obj['key']} ({file_obj['size']} bytes)")
            return 0
        
        elif args.command == 'delete':
            success = storage.delete_file(args.key)
            return 0 if success else 1
        
        elif args.command == 'stats':
            stats = storage.get_bucket_stats()
            if stats:
                print(json.dumps(stats, indent=2))
                return 0
            return 1
        
        elif args.command == 'create-folder':
            success = storage.create_folder(args.path)
            return 0 if success else 1
        
        elif args.command == 'delete-folder':
            success = storage.delete_folder(args.path)
            return 0 if success else 1
        
        else:
            logger.error(f"Unknown command: {args.command}")
            return 1
    
    except Exception as e:
        logger.error(f"Error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
