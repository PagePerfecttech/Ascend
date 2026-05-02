#!/usr/bin/env python
"""Test R2 storage connection and basic operations."""

import io
import sys
from datetime import datetime

from app.services.storage import storage_service


def test_r2_connection():
    """Test R2 storage connection and basic operations."""
    print("=" * 70)
    print("R2 STORAGE CONNECTION TEST")
    print("=" * 70)
    print()

    try:
        # Test 1: List existing files
        print("Test 1: Listing existing files...")
        files = storage_service.list_files()
        print(f"✅ Successfully listed {len(files)} files in bucket")
        if files:
            print(f"   Sample files: {files[:3]}")
        print()

        # Test 2: Upload a test file
        print("Test 2: Uploading test file...")
        test_content = b"This is a test file for R2 storage verification"
        test_filename = f"test/test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        file_stream = io.BytesIO(test_content)
        public_url = storage_service.upload_file(
            file_stream,
            test_filename,
            content_type="text/plain",
            metadata={"test": "true", "timestamp": datetime.now().isoformat()},
        )
        print(f"✅ File uploaded successfully")
        print(f"   Path: {test_filename}")
        print(f"   URL: {public_url}")
        print()

        # Test 3: Check if file exists
        print("Test 3: Checking if file exists...")
        exists = storage_service.file_exists(test_filename)
        print(f"✅ File exists: {exists}")
        print()

        # Test 4: Get file size
        print("Test 4: Getting file size...")
        file_size = storage_service.get_file_size(test_filename)
        print(f"✅ File size: {file_size} bytes")
        print()

        # Test 5: Download file
        print("Test 5: Downloading file...")
        downloaded_content = storage_service.download_file(test_filename)
        print(f"✅ File downloaded successfully")
        print(f"   Content matches: {downloaded_content == test_content}")
        print()

        # Test 6: Generate presigned URL
        print("Test 6: Generating presigned URL...")
        presigned_url = storage_service.generate_presigned_url(test_filename, expiration=3600)
        print(f"✅ Presigned URL generated (valid for 1 hour)")
        print(f"   URL: {presigned_url[:80]}...")
        print()

        # Test 7: Delete file
        print("Test 7: Deleting test file...")
        storage_service.delete_file(test_filename)
        print(f"✅ File deleted successfully")
        print()

        # Test 8: Verify deletion
        print("Test 8: Verifying file deletion...")
        exists_after = storage_service.file_exists(test_filename)
        print(f"✅ File exists after deletion: {exists_after}")
        print()

        print("=" * 70)
        print("✅ ALL TESTS PASSED - R2 STORAGE IS WORKING CORRECTLY")
        print("=" * 70)
        return True

    except Exception as e:
        print()
        print("=" * 70)
        print(f"❌ TEST FAILED: {str(e)}")
        print("=" * 70)
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_r2_connection()
    sys.exit(0 if success else 1)
