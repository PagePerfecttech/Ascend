#!/usr/bin/env python3
"""
Test Cloudflare R2 Connection and Configuration

This script tests the R2 connection and verifies all configuration is correct.

Usage:
    python scripts/test_r2_connection.py
"""

import os
import sys
from pathlib import Path
from datetime import datetime
import logging

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


class Colors:
    """ANSI color codes"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    """Print section header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")


def print_success(text):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")


def print_error(text):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")


def print_warning(text):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.RESET}")


def print_info(text):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.RESET}")


def test_environment_variables():
    """Test environment variables"""
    print_header("1. Environment Variables")
    
    required_vars = [
        'R2_ACCOUNT_ID',
        'R2_ACCESS_KEY_ID',
        'R2_SECRET_ACCESS_KEY',
        'R2_BUCKET_NAME',
        'R2_ENDPOINT',
        'R2_CUSTOM_DOMAIN'
    ]
    
    all_present = True
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask sensitive values
            if 'SECRET' in var or 'KEY' in var:
                display_value = value[:10] + '...' if len(value) > 10 else '***'
            else:
                display_value = value
            print_success(f"{var}: {display_value}")
        else:
            print_error(f"{var}: NOT SET")
            all_present = False
    
    return all_present


def test_connection():
    """Test R2 connection"""
    print_header("2. R2 Connection Test")
    
    try:
        # Get credentials
        account_id = os.getenv('R2_ACCOUNT_ID')
        access_key_id = os.getenv('R2_ACCESS_KEY_ID')
        secret_access_key = os.getenv('R2_SECRET_ACCESS_KEY')
        endpoint_url = os.getenv('R2_ENDPOINT')
        bucket_name = os.getenv('R2_BUCKET_NAME', 'aiseo')
        
        # Create S3 client
        s3_client = boto3.client(
            's3',
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            region_name='auto',
            config=Config(
                retries={'max_attempts': 3},
                connect_timeout=5,
                read_timeout=60
            )
        )
        
        print_info("Connecting to R2...")
        
        # Test 1: List buckets
        response = s3_client.list_buckets()
        buckets = [b['Name'] for b in response['Buckets']]
        print_success(f"Listed buckets: {', '.join(buckets)}")
        
        # Test 2: Check bucket exists
        if bucket_name not in buckets:
            print_error(f"Bucket '{bucket_name}' not found")
            return False
        print_success(f"Bucket '{bucket_name}' exists")
        
        # Test 3: Get bucket location
        response = s3_client.get_bucket_location(Bucket=bucket_name)
        location = response.get('LocationConstraint', 'unknown')
        print_success(f"Bucket location: {location}")
        
        # Test 4: Get bucket versioning
        response = s3_client.get_bucket_versioning(Bucket=bucket_name)
        versioning = response.get('Status', 'Not set')
        print_success(f"Bucket versioning: {versioning}")
        
        # Test 5: List objects
        response = s3_client.list_objects_v2(Bucket=bucket_name)
        object_count = response.get('KeyCount', 0)
        print_success(f"Bucket contains {object_count} objects")
        
        # Test 6: Get bucket ACL
        response = s3_client.get_bucket_acl(Bucket=bucket_name)
        owner = response.get('Owner', {}).get('DisplayName', 'unknown')
        print_success(f"Bucket owner: {owner}")
        
        return True
        
    except ClientError as e:
        print_error(f"Connection failed: {e}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        return False


def test_file_operations():
    """Test file upload/download operations"""
    print_header("3. File Operations Test")
    
    try:
        # Get credentials
        access_key_id = os.getenv('R2_ACCESS_KEY_ID')
        secret_access_key = os.getenv('R2_SECRET_ACCESS_KEY')
        endpoint_url = os.getenv('R2_ENDPOINT')
        bucket_name = os.getenv('R2_BUCKET_NAME', 'aiseo')
        cdn_domain = os.getenv('R2_CUSTOM_DOMAIN')
        
        # Create S3 client
        s3_client = boto3.client(
            's3',
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            region_name='auto'
        )
        
        # Test file
        test_key = 'test/connection-test.txt'
        test_content = b'R2 Connection Test - ' + datetime.now().isoformat().encode()
        
        # Test 1: Upload file
        print_info(f"Uploading test file: {test_key}")
        s3_client.put_object(
            Bucket=bucket_name,
            Key=test_key,
            Body=test_content,
            ContentType='text/plain'
        )
        print_success("File uploaded successfully")
        
        # Test 2: Download file
        print_info(f"Downloading test file: {test_key}")
        response = s3_client.get_object(Bucket=bucket_name, Key=test_key)
        downloaded_content = response['Body'].read()
        
        if downloaded_content == test_content:
            print_success("File downloaded successfully (content verified)")
        else:
            print_error("Downloaded content does not match uploaded content")
            return False
        
        # Test 3: Get file metadata
        response = s3_client.head_object(Bucket=bucket_name, Key=test_key)
        file_size = response.get('ContentLength', 0)
        content_type = response.get('ContentType', 'unknown')
        print_success(f"File metadata: {file_size} bytes, type: {content_type}")
        
        # Test 4: Get public URL
        if cdn_domain:
            public_url = f"https://{cdn_domain}/{test_key}"
            print_success(f"Public URL: {public_url}")
        else:
            print_warning("CDN domain not configured")
        
        # Test 5: Delete file
        print_info(f"Deleting test file: {test_key}")
        s3_client.delete_object(Bucket=bucket_name, Key=test_key)
        print_success("File deleted successfully")
        
        return True
        
    except ClientError as e:
        print_error(f"File operation failed: {e}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        return False


def test_bucket_policies():
    """Test bucket policies"""
    print_header("4. Bucket Policies Test")
    
    try:
        # Get credentials
        access_key_id = os.getenv('R2_ACCESS_KEY_ID')
        secret_access_key = os.getenv('R2_SECRET_ACCESS_KEY')
        endpoint_url = os.getenv('R2_ENDPOINT')
        bucket_name = os.getenv('R2_BUCKET_NAME', 'aiseo')
        
        # Create S3 client
        s3_client = boto3.client(
            's3',
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            region_name='auto'
        )
        
        # Test 1: Get bucket policy
        try:
            response = s3_client.get_bucket_policy(Bucket=bucket_name)
            policy = response.get('Policy', 'No policy set')
            print_success("Bucket policy retrieved")
            if policy != 'No policy set':
                print_info(f"Policy: {policy[:100]}...")
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchBucketPolicy':
                print_warning("No bucket policy set")
            else:
                raise
        
        # Test 2: Get bucket CORS
        try:
            response = s3_client.get_bucket_cors(Bucket=bucket_name)
            cors_rules = response.get('CORSRules', [])
            print_success(f"CORS configuration retrieved ({len(cors_rules)} rules)")
            for i, rule in enumerate(cors_rules):
                origins = rule.get('AllowedOrigins', [])
                methods = rule.get('AllowedMethods', [])
                print_info(f"  Rule {i+1}: Origins={origins}, Methods={methods}")
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchCORSConfiguration':
                print_warning("No CORS configuration set")
            else:
                raise
        
        return True
        
    except ClientError as e:
        print_error(f"Policy test failed: {e}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        return False


def test_bucket_stats():
    """Test bucket statistics"""
    print_header("5. Bucket Statistics")
    
    try:
        # Get credentials
        access_key_id = os.getenv('R2_ACCESS_KEY_ID')
        secret_access_key = os.getenv('R2_SECRET_ACCESS_KEY')
        endpoint_url = os.getenv('R2_ENDPOINT')
        bucket_name = os.getenv('R2_BUCKET_NAME', 'aiseo')
        
        # Create S3 client
        s3_client = boto3.client(
            's3',
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            region_name='auto'
        )
        
        # Calculate bucket stats
        total_size = 0
        object_count = 0
        
        paginator = s3_client.get_paginator('list_objects_v2')
        pages = paginator.paginate(Bucket=bucket_name)
        
        for page in pages:
            for obj in page.get('Contents', []):
                total_size += obj['Size']
                object_count += 1
        
        total_size_mb = round(total_size / (1024 * 1024), 2)
        total_size_gb = round(total_size / (1024 * 1024 * 1024), 2)
        
        print_success(f"Object count: {object_count}")
        print_success(f"Total size: {total_size_mb} MB ({total_size_gb} GB)")
        
        return True
        
    except ClientError as e:
        print_error(f"Stats test failed: {e}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        return False


def print_summary(results):
    """Print test summary"""
    print_header("Test Summary")
    
    total_tests = len(results)
    passed_tests = sum(1 for r in results.values() if r)
    failed_tests = total_tests - passed_tests
    
    print(f"Total tests: {total_tests}")
    print_success(f"Passed: {passed_tests}")
    if failed_tests > 0:
        print_error(f"Failed: {failed_tests}")
    
    print("\nDetailed Results:")
    for test_name, result in results.items():
        if result:
            print_success(f"{test_name}")
        else:
            print_error(f"{test_name}")
    
    if failed_tests == 0:
        print(f"\n{Colors.GREEN}{Colors.BOLD}All tests passed!{Colors.RESET}")
        return 0
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}Some tests failed!{Colors.RESET}")
        return 1


def main():
    """Main entry point"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}Cloudflare R2 Connection Test{Colors.RESET}")
    print(f"{Colors.BLUE}Started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}\n")
    
    results = {}
    
    # Run tests
    results['Environment Variables'] = test_environment_variables()
    results['R2 Connection'] = test_connection()
    results['File Operations'] = test_file_operations()
    results['Bucket Policies'] = test_bucket_policies()
    results['Bucket Statistics'] = test_bucket_stats()
    
    # Print summary
    exit_code = print_summary(results)
    
    print(f"\n{Colors.BLUE}Completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}\n")
    
    return exit_code


if __name__ == '__main__':
    sys.exit(main())
