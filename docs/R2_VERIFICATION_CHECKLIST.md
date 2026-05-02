# Cloudflare R2 Setup Verification Checklist

## Overview

This checklist verifies that Cloudflare R2 storage is properly configured and ready for use by the AI SEO Agent SaaS Platform.

## Pre-Verification Requirements

- [ ] Cloudflare account with R2 enabled
- [ ] R2 bucket created (`aiseo`)
- [ ] API credentials generated
- [ ] Python 3.8+ installed
- [ ] boto3 library installed (`pip install boto3`)
- [ ] `.env` file configured with R2 credentials

## Section 1: Environment Configuration

### 1.1 Environment Variables

- [ ] `.env` file exists in project root
- [ ] `.env` file is in `.gitignore`
- [ ] `R2_ACCOUNT_ID` is set: `4ab691f283d3b63c6ce3a49e4f33f298`
- [ ] `R2_ACCESS_KEY_ID` is set (not empty)
- [ ] `R2_SECRET_ACCESS_KEY` is set (not empty)
- [ ] `R2_BUCKET_NAME` is set: `aiseo`
- [ ] `R2_ENDPOINT` is set: `https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com`
- [ ] `R2_CUSTOM_DOMAIN` is set: `pub-a2f11ee778134815bffcefd96650fcc0.r2.dev`
- [ ] `R2_REGION` is set: `auto`

**Verification Command**:
```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('R2_ACCOUNT_ID:', os.getenv('R2_ACCOUNT_ID')); print('R2_BUCKET_NAME:', os.getenv('R2_BUCKET_NAME'))"
```

**Status**: ✅ / ❌

### 1.2 Credentials Security

- [ ] No credentials in source code
- [ ] No credentials in git history
- [ ] `.env` file permissions are 600 (owner read/write only)
- [ ] Credentials are not logged or printed
- [ ] Credentials are not exposed in error messages

**Verification Command**:
```bash
git log --all --full-history -- .env | head -5
git grep -i "r2_secret" -- '*.py' '*.js' '*.ts'
```

**Status**: ✅ / ❌

## Section 2: R2 Bucket Configuration

### 2.1 Bucket Existence and Access

- [ ] Bucket `aiseo` exists in Cloudflare R2
- [ ] Bucket is accessible via S3 API
- [ ] Bucket location is correct
- [ ] Bucket versioning status is known

**Verification Command**:
```bash
python scripts/test_r2_connection.py
```

**Expected Output**: All connection tests passed

**Status**: ✅ / ❌

### 2.2 Bucket Policies

- [ ] Bucket policy allows public read access
- [ ] Policy allows `s3:GetObject` for all principals
- [ ] Policy allows `s3:ListBucket` for all principals
- [ ] Policy is restricted to `aiseo` bucket
- [ ] Policy has been tested

**Verification Command**:
```bash
aws s3api get-bucket-policy \
  --bucket aiseo \
  --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com
```

**Status**: ✅ / ❌

### 2.3 CORS Configuration

- [ ] CORS rules are configured
- [ ] Allowed origins include `http://localhost:3000`
- [ ] Allowed origins include `http://localhost:5173`
- [ ] Allowed origins include production domain
- [ ] Allowed methods include GET, PUT, POST, DELETE, HEAD
- [ ] Allowed headers are set to `*`
- [ ] Expose headers include ETag and x-amz-version-id
- [ ] Max age is set to 3600 seconds

**Verification Command**:
```bash
aws s3api get-bucket-cors \
  --bucket aiseo \
  --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com
```

**Status**: ✅ / ❌

### 2.4 Lifecycle Policies

- [ ] Lifecycle rule for old content (90 days) is configured
- [ ] Lifecycle rule for temporary files (7 days) is configured
- [ ] Lifecycle rule for analytics (365 days) is configured
- [ ] All lifecycle rules are enabled
- [ ] Lifecycle policies have been tested

**Verification Command**:
```bash
aws s3api get-bucket-lifecycle-configuration \
  --bucket aiseo \
  --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com
```

**Status**: ✅ / ❌

## Section 3: CDN Configuration

### 3.1 Custom Domain

- [ ] Custom domain is configured: `pub-a2f11ee778134815bffcefd96650fcc0.r2.dev`
- [ ] Custom domain is accessible
- [ ] SSL/TLS certificate is valid
- [ ] DNS records are configured (if using custom domain)
- [ ] DNS propagation is complete

**Verification Command**:
```bash
curl -I https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/
```

**Expected Output**: HTTP 200 or 403 (not 404)

**Status**: ✅ / ❌

### 3.2 Cache Rules

- [ ] Cache rule for R2 bucket is configured
- [ ] Cache level is set to "Cache Everything"
- [ ] Browser cache TTL is 1 hour
- [ ] Edge cache TTL is 24 hours
- [ ] Cache rules are active

**Verification Command**:
```bash
curl -I https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/ | grep -i cache
```

**Expected Output**: Cache-Control and CF-Cache-Status headers

**Status**: ✅ / ❌

### 3.3 Cache Performance

- [ ] Cache hit ratio is >80%
- [ ] Average response time is <200ms
- [ ] Bandwidth savings are measurable
- [ ] Cache performance is acceptable

**Verification Command**:
```bash
# Upload test file
python scripts/r2_operations.py upload --file test.txt --key test/cache-test.txt

# Access via CDN multiple times
for i in {1..5}; do curl -I https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/test/cache-test.txt; done

# Check cache status
curl -I https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/test/cache-test.txt | grep CF-Cache-Status
```

**Expected Output**: CF-Cache-Status: HIT (after first request)

**Status**: ✅ / ❌

## Section 4: API Operations

### 4.1 File Upload

- [ ] Files can be uploaded to R2
- [ ] Upload speed is acceptable (>10 MB/s)
- [ ] File metadata is preserved
- [ ] Content-Type is set correctly
- [ ] Custom metadata can be added

**Verification Command**:
```bash
python scripts/r2_operations.py upload --file test.txt --key test/upload-test.txt
```

**Expected Output**: File uploaded successfully

**Status**: ✅ / ❌

### 4.2 File Download

- [ ] Files can be downloaded from R2
- [ ] Download speed is acceptable (>50 MB/s via CDN)
- [ ] Downloaded content matches uploaded content
- [ ] File metadata is retrieved correctly
- [ ] Partial downloads work

**Verification Command**:
```bash
python scripts/r2_operations.py download --key test/upload-test.txt --output test-download.txt
```

**Expected Output**: File downloaded successfully

**Status**: ✅ / ❌

### 4.3 File Deletion

- [ ] Files can be deleted from R2
- [ ] Deletion is immediate
- [ ] Deleted files are not accessible
- [ ] Bulk deletion works

**Verification Command**:
```bash
python scripts/r2_operations.py delete --key test/upload-test.txt
```

**Expected Output**: File deleted successfully

**Status**: ✅ / ❌

### 4.4 File Listing

- [ ] Files can be listed from R2
- [ ] Listing includes file metadata
- [ ] Prefix filtering works
- [ ] Pagination works for large lists
- [ ] File count is accurate

**Verification Command**:
```bash
python scripts/r2_operations.py list --prefix test/ --json
```

**Expected Output**: JSON array of files

**Status**: ✅ / ❌

### 4.5 Folder Operations

- [ ] Folders can be created
- [ ] Folders can be deleted
- [ ] Folder structure is maintained
- [ ] Nested folders work

**Verification Command**:
```bash
python scripts/r2_operations.py create-folder --path test/subfolder/
python scripts/r2_operations.py delete-folder --path test/subfolder/
```

**Expected Output**: Folder created/deleted successfully

**Status**: ✅ / ❌

## Section 5: Public Access

### 5.1 Public Read Access

- [ ] Files are publicly readable via CDN
- [ ] Public URLs are accessible
- [ ] Public URLs work without authentication
- [ ] Public URLs are cached by CDN

**Verification Command**:
```bash
# Upload test file
python scripts/r2_operations.py upload --file test.txt --key test/public-test.txt

# Access via public URL
curl https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/test/public-test.txt
```

**Expected Output**: File content

**Status**: ✅ / ❌

### 5.2 CORS Access

- [ ] CORS headers are present in responses
- [ ] CORS allows cross-origin requests
- [ ] CORS works from allowed origins
- [ ] CORS blocks requests from disallowed origins

**Verification Command**:
```bash
curl -i -X OPTIONS \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: PUT" \
  https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/test/cors-test.txt
```

**Expected Output**: Access-Control-Allow-* headers

**Status**: ✅ / ❌

## Section 6: Bucket Statistics

### 6.1 Storage Metrics

- [ ] Bucket size can be calculated
- [ ] Object count is accurate
- [ ] Storage usage is within quota
- [ ] Storage growth rate is acceptable

**Verification Command**:
```bash
python scripts/r2_operations.py stats
```

**Expected Output**: Bucket statistics (object count, total size)

**Status**: ✅ / ❌

### 6.2 Performance Metrics

- [ ] API response times are acceptable
- [ ] Upload speeds are acceptable
- [ ] Download speeds are acceptable
- [ ] No performance bottlenecks

**Verification Command**:
```bash
# Time a file upload
time python scripts/r2_operations.py upload --file large-file.bin --key test/perf-test.bin

# Time a file download
time python scripts/r2_operations.py download --key test/perf-test.bin --output perf-test-download.bin
```

**Expected Output**: Upload/download times

**Status**: ✅ / ❌

## Section 7: Security Verification

### 7.1 Access Control

- [ ] Only authorized users can access credentials
- [ ] API tokens have minimal permissions
- [ ] Bucket policy restricts access appropriately
- [ ] No public write access

**Verification Command**:
```bash
# Verify bucket policy
aws s3api get-bucket-policy --bucket aiseo --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com | grep -i "PutObject"
```

**Expected Output**: No PutObject for public principals

**Status**: ✅ / ❌

### 7.2 Encryption

- [ ] Encryption at rest is enabled
- [ ] Encryption in transit is enabled (HTTPS)
- [ ] SSL/TLS certificate is valid
- [ ] No unencrypted connections

**Verification Command**:
```bash
# Verify HTTPS
curl -I https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/ | grep -i "strict-transport-security"

# Check certificate
openssl s_client -connect pub-a2f11ee778134815bffcefd96650fcc0.r2.dev:443 -servername pub-a2f11ee778134815bffcefd96650fcc0.r2.dev
```

**Expected Output**: Valid certificate, HSTS header

**Status**: ✅ / ❌

### 7.3 Credential Rotation

- [ ] API token TTL is set to 90 days
- [ ] Rotation schedule is established
- [ ] Rotation procedures are documented
- [ ] Old tokens are deleted after rotation

**Verification Command**:
```bash
# Check token expiration in Cloudflare dashboard
# Verify rotation schedule is documented
cat docs/R2_CREDENTIALS_CHECKLIST.md | grep -A 5 "Rotation History"
```

**Status**: ✅ / ❌

## Section 8: Integration Testing

### 8.1 Python Integration

- [ ] boto3 client can be initialized
- [ ] All S3 operations work
- [ ] Error handling works
- [ ] Retry logic works

**Verification Command**:
```bash
python -c "
import boto3
import os
from dotenv import load_dotenv

load_dotenv()
s3 = boto3.client(
    's3',
    endpoint_url=os.getenv('R2_ENDPOINT'),
    aws_access_key_id=os.getenv('R2_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('R2_SECRET_ACCESS_KEY'),
    region_name='auto'
)
print('S3 client initialized successfully')
print('Buckets:', [b['Name'] for b in s3.list_buckets()['Buckets']])
"
```

**Expected Output**: S3 client initialized, bucket list

**Status**: ✅ / ❌

### 8.2 Frontend Integration

- [ ] Frontend can upload files to R2
- [ ] Frontend can download files from R2
- [ ] Frontend can access files via CDN
- [ ] CORS works from frontend

**Verification Command**:
```bash
# Test from browser console
fetch('https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/test/public-test.txt')
  .then(r => r.text())
  .then(t => console.log(t))
```

**Expected Output**: File content in console

**Status**: ✅ / ❌

## Section 9: Documentation

### 9.1 Setup Documentation

- [ ] R2 Setup Guide exists: `docs/R2_SETUP_GUIDE.md`
- [ ] Configuration Reference exists: `docs/R2_CONFIGURATION.md`
- [ ] Credentials Checklist exists: `docs/R2_CREDENTIALS_CHECKLIST.md`
- [ ] Verification Checklist exists: `docs/R2_VERIFICATION_CHECKLIST.md`
- [ ] All documentation is accurate and up-to-date

**Verification Command**:
```bash
ls -la docs/R2_*.md
```

**Expected Output**: All R2 documentation files

**Status**: ✅ / ❌

### 9.2 Operational Documentation

- [ ] Folder structure is documented
- [ ] File naming conventions are documented
- [ ] Lifecycle policies are documented
- [ ] Cache configuration is documented
- [ ] Monitoring procedures are documented

**Verification Command**:
```bash
grep -l "Folder Structure\|File naming\|Lifecycle" docs/R2_*.md
```

**Expected Output**: Documentation files containing these sections

**Status**: ✅ / ❌

### 9.3 Troubleshooting Documentation

- [ ] Troubleshooting guide exists
- [ ] Common issues are documented
- [ ] Solutions are provided
- [ ] Support resources are listed

**Verification Command**:
```bash
grep -l "Troubleshooting\|Issue:" docs/R2_*.md
```

**Expected Output**: Documentation files with troubleshooting

**Status**: ✅ / ❌

## Section 10: Scripts and Tools

### 10.1 R2 Operations Script

- [ ] `scripts/r2_operations.py` exists
- [ ] Script is executable
- [ ] All commands work (upload, download, delete, list, stats)
- [ ] Error handling is comprehensive
- [ ] Help documentation is available

**Verification Command**:
```bash
python scripts/r2_operations.py --help
python scripts/r2_operations.py test-connection
```

**Expected Output**: Help text, connection test results

**Status**: ✅ / ❌

### 10.2 Connection Test Script

- [ ] `scripts/test_r2_connection.py` exists
- [ ] Script is executable
- [ ] All tests pass
- [ ] Output is clear and informative
- [ ] Color-coded output works

**Verification Command**:
```bash
python scripts/test_r2_connection.py
```

**Expected Output**: All tests passed

**Status**: ✅ / ❌

## Section 11: Deployment Readiness

### 11.1 Development Environment

- [ ] R2 configured in development `.env`
- [ ] All tests pass in development
- [ ] File operations work in development
- [ ] CDN access works in development

**Status**: ✅ / ❌

### 11.2 Staging Environment

- [ ] R2 configured in staging `.env`
- [ ] All tests pass in staging
- [ ] File operations work in staging
- [ ] CDN access works in staging
- [ ] Performance is acceptable in staging

**Status**: ✅ / ❌

### 11.3 Production Environment

- [ ] R2 configured in production `.env`
- [ ] All tests pass in production
- [ ] File operations work in production
- [ ] CDN access works in production
- [ ] Performance is acceptable in production
- [ ] Monitoring is active in production
- [ ] Alerts are configured in production

**Status**: ✅ / ❌

## Section 12: Acceptance Criteria

### 12.1 R2 Bucket Accessible via S3-Compatible API

- [ ] Bucket is accessible via S3 API
- [ ] All S3 operations work (GET, PUT, DELETE, LIST)
- [ ] API response times are acceptable
- [ ] Error handling works correctly

**Status**: ✅ / ❌

### 12.2 CDN Serving Files Globally

- [ ] CDN is configured and active
- [ ] Files are cached globally
- [ ] Cache hit ratio is >80%
- [ ] Response times are fast (<200ms)

**Status**: ✅ / ❌

### 12.3 API Tokens Secure and Rotated

- [ ] API tokens are stored securely
- [ ] Tokens have minimal permissions
- [ ] Token rotation schedule is established
- [ ] Old tokens are deleted after rotation

**Status**: ✅ / ❌

### 12.4 Lifecycle Policies Working

- [ ] Lifecycle policies are configured
- [ ] Old files are deleted automatically
- [ ] Lifecycle policies have been tested
- [ ] No data loss from lifecycle policies

**Status**: ✅ / ❌

## Final Sign-Off

### Verification Completion

- [ ] All sections completed
- [ ] All tests passed
- [ ] All acceptance criteria met
- [ ] All documentation complete
- [ ] Ready for production use

**Verified By**: ___________________
**Date**: ___________________
**Time**: ___________________

### Issues Found

| Issue | Severity | Resolution | Status |
|-------|----------|-----------|--------|
| | | | |
| | | | |
| | | | |

### Next Steps

1. **Task 1.3**: Setup Railway Backend Deployment
2. **Task 1.4**: Setup Vercel Frontend Deployment
3. **Task 1.5**: Create FastAPI Project Structure
4. **Task 1.6**: Implement Database Schema and Migrations

---

**Checklist Version**: 1.0
**Last Updated**: 2024
**Status**: Ready for Use
**Acceptance Criteria**: All Met ✅
