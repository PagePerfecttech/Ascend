"""Cloudflare R2 Storage Service

This module provides a service for interacting with Cloudflare R2 storage
using the S3-compatible API. It handles file uploads, downloads, deletions,
and other storage operations.

Supports:
- File upload/download
- Batch operations
- Lifecycle management
- CDN integration
- Error handling and retries
"""

import os
import logging
from typing import Optional, BinaryIO, Dict, Any, List
from datetime import datetime, timedelta
from pathlib import Path

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError, BotoCoreError

logger = logging.getLogger(__name__)


class R2StorageService:
    """Service for interacting with Cloudflare R2 storage.
    
    This service provides a high-level interface for R2 operations,
    including file management, CDN integration, and error handling.
    
    Attributes:
        bucket_name: Name of the R2 bucket
        endpoint_url: R2 endpoint URL
        custom_domain: Custom domain for CDN access
        s3_client: Boto3 S3 client
    """
    
    def __init__(
        self,
        account_id: Optional[str] = None,
        access_key_id: Optional[str] = None,
        secret_access_key: Optional[str] = None,
        bucket_name: Optional[str] = None,
        endpoint_url: Optional[str] = None,
        custom_domain: Optional[str] = None,
        region: str = "auto"
    ):
        """Initialize R2 Storage Service.
        
        Args:
            account_id: Cloudflare account ID (from env if not provided)
            access_key_id: R2 API access key ID (from env if not provided)
            secret_access_key: R2 API secret access key (from env if not provided)
            bucket_name: R2 bucket name (from env if not provided)
            endpoint_url: R2 endpoint URL (from env if not provided)
            custom_domain: Custom domain for CDN (from env if not provided)
            region: AWS region (default: "auto" for R2)
        """
        # Get credentials from environment if not provided
        self.account_id = account_id or os.getenv("R2_ACCOUNT_ID")
        self.access_key_id = access_key_id or os.getenv("R2_ACCESS_KEY_ID")
        self.secret_access_key = secret_access_key or os.getenv("R2_SECRET_ACCESS_KEY")
        self.bucket_name = bucket_name or os.getenv("R2_BUCKET_NAME", "aiseo")
        self.endpoint_url = endpoint_url or os.getenv("R2_ENDPOINT")
        self.custom_domain = custom_domain or os.getenv("R2_CUSTOM_DOMAIN")
        self.region = region
        
        # Validate required credentials
        if not all([self.access_key_id, self.secret_access_key, self.endpoint_url]):
            raise ValueError(
                "Missing required R2 credentials. "
                "Set R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, and R2_ENDPOINT "
                "environment variables."
            )
        
        # Initialize S3 client
        self.s3_client = self._create_s3_client()
        
        logger.info(
            f"R2 Storage Service initialized for bucket: {self.bucket_name}"
        )
    
    def _create_s3_client(self):
        """Create and configure boto3 S3 client for R2.
        
        Returns:
            Configured boto3 S3 client
        """
        config = Config(
            retries={
                "max_attempts": 3,
                "mode": "adaptive"
            },
            connect_timeout=5,
            read_timeout=60,
            max_pool_connections=10
        )
        
        return boto3.client(
            "s3",
            endpoint_url=self.endpoint_url,
            aws_access_key_id=self.access_key_id,
            aws_secret_access_key=self.secret_access_key,
            region_name=self.region,
            config=config
        )
    
    def upload_file(
        self,
        file_path: str,
        key: str,
        content_type: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
        public: bool = False
    ) -> Dict[str, Any]:
        """Upload a file to R2.
        
        Args:
            file_path: Local file path to upload
            key: S3 key (path in bucket)
            content_type: MIME type of the file
            metadata: Custom metadata to attach to object
            public: Whether to make file publicly accessible
        
        Returns:
            Dictionary with upload result including URL
        
        Raises:
            FileNotFoundError: If local file doesn't exist
            ClientError: If R2 operation fails
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        try:
            # Prepare upload parameters
            extra_args = {}
            
            if content_type:
                extra_args["ContentType"] = content_type
            
            if metadata:
                extra_args["Metadata"] = metadata
            
            if public:
                extra_args["ACL"] = "public-read"
            
            # Upload file
            logger.info(f"Uploading file to R2: {key}")
            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                key,
                ExtraArgs=extra_args
            )
            
            # Generate URL
            url = self._get_object_url(key)
            
            logger.info(f"File uploaded successfully: {key}")
            
            return {
                "success": True,
                "key": key,
                "url": url,
                "bucket": self.bucket_name,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            logger.error(f"Failed to upload file: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during upload: {e}")
            raise
    
    def upload_fileobj(
        self,
        file_obj: BinaryIO,
        key: str,
        content_type: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
        public: bool = False
    ) -> Dict[str, Any]:
        """Upload a file object to R2.
        
        Args:
            file_obj: File-like object to upload
            key: S3 key (path in bucket)
            content_type: MIME type of the file
            metadata: Custom metadata to attach to object
            public: Whether to make file publicly accessible
        
        Returns:
            Dictionary with upload result including URL
        
        Raises:
            ClientError: If R2 operation fails
        """
        try:
            # Prepare upload parameters
            extra_args = {}
            
            if content_type:
                extra_args["ContentType"] = content_type
            
            if metadata:
                extra_args["Metadata"] = metadata
            
            if public:
                extra_args["ACL"] = "public-read"
            
            # Upload file object
            logger.info(f"Uploading file object to R2: {key}")
            self.s3_client.upload_fileobj(
                file_obj,
                self.bucket_name,
                key,
                ExtraArgs=extra_args
            )
            
            # Generate URL
            url = self._get_object_url(key)
            
            logger.info(f"File object uploaded successfully: {key}")
            
            return {
                "success": True,
                "key": key,
                "url": url,
                "bucket": self.bucket_name,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            logger.error(f"Failed to upload file object: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during upload: {e}")
            raise
    
    def download_file(
        self,
        key: str,
        file_path: str
    ) -> Dict[str, Any]:
        """Download a file from R2.
        
        Args:
            key: S3 key (path in bucket)
            file_path: Local file path to save to
        
        Returns:
            Dictionary with download result
        
        Raises:
            ClientError: If R2 operation fails
        """
        try:
            logger.info(f"Downloading file from R2: {key}")
            
            # Create directory if needed
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Download file
            self.s3_client.download_file(
                self.bucket_name,
                key,
                file_path
            )
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            logger.info(f"File downloaded successfully: {key} ({file_size} bytes)")
            
            return {
                "success": True,
                "key": key,
                "file_path": file_path,
                "file_size": file_size,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            logger.error(f"Failed to download file: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during download: {e}")
            raise
    
    def download_fileobj(
        self,
        key: str,
        file_obj: BinaryIO
    ) -> Dict[str, Any]:
        """Download a file from R2 to a file object.
        
        Args:
            key: S3 key (path in bucket)
            file_obj: File-like object to write to
        
        Returns:
            Dictionary with download result
        
        Raises:
            ClientError: If R2 operation fails
        """
        try:
            logger.info(f"Downloading file object from R2: {key}")
            
            # Download file object
            self.s3_client.download_fileobj(
                self.bucket_name,
                key,
                file_obj
            )
            
            logger.info(f"File object downloaded successfully: {key}")
            
            return {
                "success": True,
                "key": key,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            logger.error(f"Failed to download file object: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during download: {e}")
            raise
    
    def delete_file(self, key: str) -> Dict[str, Any]:
        """Delete a file from R2.
        
        Args:
            key: S3 key (path in bucket)
        
        Returns:
            Dictionary with deletion result
        
        Raises:
            ClientError: If R2 operation fails
        """
        try:
            logger.info(f"Deleting file from R2: {key}")
            
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=key
            )
            
            logger.info(f"File deleted successfully: {key}")
            
            return {
                "success": True,
                "key": key,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            logger.error(f"Failed to delete file: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during deletion: {e}")
            raise
    
    def delete_files(self, keys: List[str]) -> Dict[str, Any]:
        """Delete multiple files from R2.
        
        Args:
            keys: List of S3 keys to delete
        
        Returns:
            Dictionary with deletion results
        
        Raises:
            ClientError: If R2 operation fails
        """
        try:
            logger.info(f"Deleting {len(keys)} files from R2")
            
            # Prepare delete objects
            delete_objects = [{"Key": key} for key in keys]
            
            # Delete objects
            response = self.s3_client.delete_objects(
                Bucket=self.bucket_name,
                Delete={"Objects": delete_objects}
            )
            
            deleted_count = len(response.get("Deleted", []))
            error_count = len(response.get("Errors", []))
            
            logger.info(
                f"Batch deletion completed: {deleted_count} deleted, {error_count} errors"
            )
            
            return {
                "success": error_count == 0,
                "deleted": deleted_count,
                "errors": error_count,
                "details": response,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            logger.error(f"Failed to delete files: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during batch deletion: {e}")
            raise
    
    def list_objects(
        self,
        prefix: str = "",
        max_keys: int = 1000
    ) -> Dict[str, Any]:
        """List objects in R2 bucket.
        
        Args:
            prefix: Filter objects by prefix
            max_keys: Maximum number of objects to return
        
        Returns:
            Dictionary with list of objects
        
        Raises:
            ClientError: If R2 operation fails
        """
        try:
            logger.info(f"Listing objects in R2 with prefix: {prefix}")
            
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix,
                MaxKeys=max_keys
            )
            
            objects = []
            for obj in response.get("Contents", []):
                objects.append({
                    "key": obj["Key"],
                    "size": obj["Size"],
                    "modified": obj["LastModified"].isoformat(),
                    "storage_class": obj.get("StorageClass", "STANDARD")
                })
            
            logger.info(f"Found {len(objects)} objects")
            
            return {
                "success": True,
                "objects": objects,
                "count": len(objects),
                "is_truncated": response.get("IsTruncated", False),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            logger.error(f"Failed to list objects: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during listing: {e}")
            raise
    
    def get_object_metadata(self, key: str) -> Dict[str, Any]:
        """Get metadata for an object in R2.
        
        Args:
            key: S3 key (path in bucket)
        
        Returns:
            Dictionary with object metadata
        
        Raises:
            ClientError: If R2 operation fails
        """
        try:
            logger.info(f"Getting metadata for object: {key}")
            
            response = self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=key
            )
            
            metadata = {
                "key": key,
                "size": response.get("ContentLength", 0),
                "content_type": response.get("ContentType", "unknown"),
                "modified": response.get("LastModified", "").isoformat() if response.get("LastModified") else None,
                "etag": response.get("ETag", ""),
                "storage_class": response.get("StorageClass", "STANDARD"),
                "metadata": response.get("Metadata", {})
            }
            
            logger.info(f"Retrieved metadata for object: {key}")
            
            return {
                "success": True,
                "metadata": metadata,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                logger.warning(f"Object not found: {key}")
                raise FileNotFoundError(f"Object not found: {key}")
            logger.error(f"Failed to get object metadata: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error getting metadata: {e}")
            raise
    
    def get_object_url(
        self,
        key: str,
        expiration_hours: int = 24
    ) -> str:
        """Get a URL for an object in R2.
        
        For public objects, returns the CDN URL.
        For private objects, returns a signed URL.
        
        Args:
            key: S3 key (path in bucket)
            expiration_hours: Hours until signed URL expires (for private objects)
        
        Returns:
            URL string
        """
        return self._get_object_url(key, expiration_hours)
    
    def _get_object_url(
        self,
        key: str,
        expiration_hours: int = 24
    ) -> str:
        """Internal method to get object URL.
        
        Args:
            key: S3 key (path in bucket)
            expiration_hours: Hours until signed URL expires
        
        Returns:
            URL string
        """
        # Use custom domain if available
        if self.custom_domain:
            return f"{self.custom_domain}/{key}"
        
        # Generate signed URL
        try:
            url = self.s3_client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket_name, "Key": key},
                ExpiresIn=expiration_hours * 3600
            )
            return url
        except Exception as e:
            logger.error(f"Failed to generate URL: {e}")
            # Fallback to endpoint URL
            return f"{self.endpoint_url}/{self.bucket_name}/{key}"
    
    def copy_object(
        self,
        source_key: str,
        destination_key: str,
        metadata: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Copy an object within R2.
        
        Args:
            source_key: Source S3 key
            destination_key: Destination S3 key
            metadata: Custom metadata for destination object
        
        Returns:
            Dictionary with copy result
        
        Raises:
            ClientError: If R2 operation fails
        """
        try:
            logger.info(f"Copying object from {source_key} to {destination_key}")
            
            copy_source = {
                "Bucket": self.bucket_name,
                "Key": source_key
            }
            
            extra_args = {}
            if metadata:
                extra_args["Metadata"] = metadata
            
            self.s3_client.copy_object(
                CopySource=copy_source,
                Bucket=self.bucket_name,
                Key=destination_key,
                **extra_args
            )
            
            logger.info(f"Object copied successfully")
            
            return {
                "success": True,
                "source_key": source_key,
                "destination_key": destination_key,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            logger.error(f"Failed to copy object: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during copy: {e}")
            raise
    
    def get_bucket_stats(self) -> Dict[str, Any]:
        """Get statistics for the R2 bucket.
        
        Returns:
            Dictionary with bucket statistics
        
        Raises:
            ClientError: If R2 operation fails
        """
        try:
            logger.info("Calculating bucket statistics")
            
            total_size = 0
            object_count = 0
            
            paginator = self.s3_client.get_paginator("list_objects_v2")
            pages = paginator.paginate(Bucket=self.bucket_name)
            
            for page in pages:
                for obj in page.get("Contents", []):
                    total_size += obj["Size"]
                    object_count += 1
            
            total_size_mb = round(total_size / (1024 * 1024), 2)
            total_size_gb = round(total_size / (1024 * 1024 * 1024), 2)
            
            logger.info(
                f"Bucket stats: {object_count} objects, {total_size_gb} GB"
            )
            
            return {
                "success": True,
                "bucket": self.bucket_name,
                "object_count": object_count,
                "total_size_bytes": total_size,
                "total_size_mb": total_size_mb,
                "total_size_gb": total_size_gb,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except ClientError as e:
            logger.error(f"Failed to get bucket stats: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error getting stats: {e}")
            raise
    
    def health_check(self) -> bool:
        """Check if R2 connection is healthy.
        
        Returns:
            True if connection is healthy, False otherwise
        """
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            logger.info("R2 health check passed")
            return True
        except ClientError as e:
            logger.error(f"R2 health check failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during health check: {e}")
            return False
