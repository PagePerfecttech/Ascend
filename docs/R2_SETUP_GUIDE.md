# Cloudflare R2 Storage Setup Guide

## Overview

Cloudflare R2 is an S3-compatible object storage service that provides:
- **Global CDN Integration**: Automatic CDN caching for all files
- **S3-Compatible API**: Drop-in replacement for AWS S3
- **Cost-Effective**: No egress fees, predictable pricing
- **High Performance**: Global edge locations for fast access
- **Security**: Encryption at rest and in transit

This guide covers the complete setup of Cloudflare R2 for the AI SEO Agent SaaS Platform.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
│  (FastAPI Backend, React Frontend, AI Agents)               │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼──────────┐    ┌────────▼──────────┐
│  R2 API Client   │    │  CDN Integration  │
│  (S3-compatible) │    │  (Global Cache)   │
└───────┬──────────┘    └────────┬──────────┘
        │                        │
        └────────────┬───────────┘
                     │
        ┌────────────▼────────────┐
        │  Cloudflare R2 Bucket   │
        │  (aiseo)                │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  Global CDN Network     │
        │  (pub-a2f11ee...)       │
        └─────────────────────────┘
```

## Use Cases

### 1. Blog Content Storage (Requirement 11)
- Generated blog posts and variations
- Featured images and media
- SEO metadata and structured data
- Content versions and drafts

### 2. Outreach Templates and Link Data (Requirement 12)
- Email outreach templates
- Link tracking data
- Backlink profiles
- Competitor analysis reports

### 3. Analytics Data and Reports (Requirement 19)
- Performance analytics data
- Ranking history exports
- Traffic reports
- Competitor intelligence reports

## Prerequisites

- Cloudflare account (free or paid)
- R2 subscription enabled
- AWS CLI or boto3 (for testing)
- Python 3.8+ (for scripts)

## Step-by-Step Setup

### Step 1: Create Cloudflare R2 Bucket

#### 1.1 Access Cloudflare Dashboard
1. Go to https://dash.cloudflare.com
2. Log in with your Cloudflare account
3. Navigate to **R2** in the left sidebar
4. Click **Create bucket**

#### 1.2 Configure Bucket Settings
1. **Bucket Name**: `aiseo`
2. **Region**: Select appropriate region (e.g., `wnam` for North America)
3. Click **Create bucket**

#### 1.3 Verify Bucket Creation
```bash
# List buckets using AWS CLI
aws s3 ls \
  --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com \
  --access-key-id $R2_ACCESS_KEY_ID \
  --secret-access-key $R2_SECRET_ACCESS_KEY
```

### Step 2: Configure Bucket Policies and CORS

#### 2.1 Set Bucket Policy for Public Read Access

Navigate to **R2 > aiseo > Settings > Bucket policies** and add:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::aiseo/*"
    },
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::aiseo"
    }
  ]
}
```

#### 2.2 Configure CORS Settings

Navigate to **R2 > aiseo > Settings > CORS** and add:

```json
[
  {
    "AllowedOrigins": [
      "http://localhost:3000",
      "http://localhost:5173",
      "https://yourdomain.com"
    ],
    "AllowedMethods": [
      "GET",
      "PUT",
      "POST",
      "DELETE",
      "HEAD"
    ],
    "AllowedHeaders": [
      "*"
    ],
    "ExposeHeaders": [
      "ETag",
      "x-amz-version-id"
    ],
    "MaxAgeSeconds": 3600
  }
]
```

#### 2.3 Verify CORS Configuration

```bash
# Test CORS with curl
curl -i -X OPTIONS \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: PUT" \
  https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/test
```

### Step 3: Set Up CDN Integration

#### 3.1 Create Custom Domain

1. Navigate to **R2 > aiseo > Settings > Custom domains**
2. Click **Connect domain**
3. Enter domain: `pub-a2f11ee778134815bffcefd96650fcc0.r2.dev`
4. Click **Connect**

#### 3.2 Configure CDN Caching Rules

1. Navigate to **Caching > Cache Rules**
2. Create rule for R2 bucket:
   - **URL path**: `pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/*`
   - **Cache level**: Cache Everything
   - **Browser cache TTL**: 1 hour
   - **Edge cache TTL**: 24 hours

#### 3.3 Verify CDN Access

```bash
# Test CDN access
curl -I https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/

# Check cache headers
curl -I https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/ | grep -i cache
```

### Step 4: Create API Tokens for Programmatic Access

#### 4.1 Generate R2 API Token

1. Navigate to **R2 > API Tokens**
2. Click **Create API token**
3. Configure token:
   - **Token name**: `aiseo-api-token`
   - **Permissions**: 
     - Object Read
     - Object Write
     - Object Delete
     - Bucket Read
     - Bucket Write
   - **TTL**: 90 days (or custom)
   - **Bucket access**: Specific bucket (aiseo)

4. Copy credentials:
   - Access Key ID
   - Secret Access Key

#### 4.2 Store Credentials Securely

Add to `.env`:
```bash
R2_ACCOUNT_ID=4ab691f283d3b63c6ce3a49e4f33f298
R2_ACCESS_KEY_ID=your-access-key-id
R2_SECRET_ACCESS_KEY=your-secret-access-key
R2_BUCKET_NAME=aiseo
R2_ENDPOINT=https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com
R2_CUSTOM_DOMAIN=pub-a2f11ee778134815bffcefd96650fcc0.r2.dev
```

#### 4.3 Rotate API Tokens

**Rotation Schedule**: Every 90 days

**Rotation Process**:
1. Create new API token
2. Update `.env` with new credentials
3. Deploy updated configuration
4. Verify new token works
5. Delete old token

### Step 5: Test S3-Compatible API Access

#### 5.1 Install Required Libraries

```bash
pip install boto3 python-dotenv
```

#### 5.2 Test Connection

```python
import boto3
from dotenv import load_dotenv
import os

load_dotenv()

# Create S3 client
s3_client = boto3.client(
    's3',
    endpoint_url=os.getenv('R2_ENDPOINT'),
    aws_access_key_id=os.getenv('R2_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('R2_SECRET_ACCESS_KEY'),
    region_name='auto'
)

# List buckets
response = s3_client.list_buckets()
print("Buckets:", [b['Name'] for b in response['Buckets']])

# Upload test file
s3_client.put_object(
    Bucket='aiseo',
    Key='test.txt',
    Body=b'Hello, R2!'
)

# List objects
response = s3_client.list_objects_v2(Bucket='aiseo')
print("Objects:", [obj['Key'] for obj in response.get('Contents', [])])

# Download test file
response = s3_client.get_object(Bucket='aiseo', Key='test.txt')
print("Content:", response['Body'].read().decode())

# Delete test file
s3_client.delete_object(Bucket='aiseo', Key='test.txt')
```

#### 5.3 Run Test Script

```bash
python scripts/test_r2_connection.py
```

### Step 6: Set Up Lifecycle Policies for Old Files

#### 6.1 Configure Lifecycle Rules

Navigate to **R2 > aiseo > Settings > Lifecycle rules** and add:

**Rule 1: Archive Old Content**
```
- Name: Archive old content
- Apply to: Objects with prefix "content/"
- Action: Delete after 90 days
- Status: Enabled
```

**Rule 2: Clean Up Temporary Files**
```
- Name: Clean temporary files
- Apply to: Objects with prefix "temp/"
- Action: Delete after 7 days
- Status: Enabled
```

**Rule 3: Archive Analytics Data**
```
- Name: Archive analytics
- Apply to: Objects with prefix "analytics/"
- Action: Delete after 365 days
- Status: Enabled
```

#### 6.2 Verify Lifecycle Rules

```bash
# List lifecycle rules
aws s3api get-bucket-lifecycle-configuration \
  --bucket aiseo \
  --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com
```

### Step 7: Configure Custom Domain for R2 Bucket

#### 7.1 Add Custom Domain

1. Navigate to **R2 > aiseo > Settings > Custom domains**
2. Click **Connect domain**
3. Enter domain: `pub-a2f11ee778134815bffcefd96650fcc0.r2.dev`
4. Click **Connect**

#### 7.2 Configure DNS (if using custom domain)

If using a custom domain (e.g., `cdn.yourdomain.com`):

1. Add CNAME record in DNS:
   ```
   cdn.yourdomain.com CNAME pub-a2f11ee778134815bffcefd96650fcc0.r2.dev
   ```

2. Wait for DNS propagation (5-30 minutes)

3. Verify DNS:
   ```bash
   nslookup cdn.yourdomain.com
   ```

#### 7.3 Test Custom Domain Access

```bash
# Test access via custom domain
curl -I https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/

# Upload and access file
aws s3 cp test.txt s3://aiseo/test.txt \
  --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com

# Access via CDN
curl https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/test.txt
```

### Step 8: Document R2 Configuration and Credentials

#### 8.1 Create Configuration Document

Create `docs/R2_CONFIGURATION.md`:

```markdown
# R2 Configuration Reference

## Account Details
- Account ID: 4ab691f283d3b63c6ce3a49e4f33f298
- Bucket Name: aiseo
- Region: auto

## Endpoints
- S3 API Endpoint: https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com
- CDN Domain: https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev

## API Credentials
- Access Key ID: [Stored in .env as R2_ACCESS_KEY_ID]
- Secret Access Key: [Stored in .env as R2_SECRET_ACCESS_KEY]

## Bucket Policies
- Public read access enabled
- CORS configured for frontend domains
- Lifecycle policies configured

## CDN Configuration
- Cache level: Cache Everything
- Browser cache TTL: 1 hour
- Edge cache TTL: 24 hours
```

#### 8.2 Create Credentials Checklist

Create `docs/R2_CREDENTIALS_CHECKLIST.md`:

```markdown
# R2 Credentials and Security Checklist

## Credentials Storage
- [ ] R2_ACCOUNT_ID stored in .env
- [ ] R2_ACCESS_KEY_ID stored in .env
- [ ] R2_SECRET_ACCESS_KEY stored in .env
- [ ] .env file added to .gitignore
- [ ] Credentials not committed to git

## API Token Management
- [ ] API token created with appropriate permissions
- [ ] Token TTL set to 90 days
- [ ] Token restricted to aiseo bucket
- [ ] Token rotation schedule established
- [ ] Old tokens deleted after rotation

## Security Measures
- [ ] Bucket policy configured for public read
- [ ] CORS configured for allowed origins
- [ ] SSL/TLS enabled for all connections
- [ ] Lifecycle policies configured
- [ ] Access logs enabled (optional)

## Monitoring
- [ ] Bucket size monitored
- [ ] API usage monitored
- [ ] CDN cache hit ratio monitored
- [ ] Error rates monitored
```

## Environment Configuration

### .env Configuration

Add to `.env`:

```bash
# ============================================================================
# CLOUDFLARE R2 STORAGE CONFIGURATION
# ============================================================================

# R2 Account and Bucket
R2_ACCOUNT_ID=4ab691f283d3b63c6ce3a49e4f33f298
R2_BUCKET_NAME=aiseo
R2_REGION=auto

# R2 API Credentials
R2_ACCESS_KEY_ID=your-access-key-id
R2_SECRET_ACCESS_KEY=your-secret-access-key

# R2 Endpoints
R2_ENDPOINT=https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com
R2_CUSTOM_DOMAIN=pub-a2f11ee778134815bffcefd96650fcc0.r2.dev

# Storage Configuration
STORAGE_TYPE=r2
STORAGE_PROVIDER=cloudflare

# CDN Configuration
CDN_ENABLED=true
CDN_CACHE_TTL=3600
CDN_CACHE_LEVEL=cache_everything

# File Upload Configuration
MAX_FILE_SIZE=104857600  # 100MB
ALLOWED_FILE_TYPES=pdf,doc,docx,xls,xlsx,ppt,pptx,txt,csv,json,jpg,jpeg,png,gif,webp,mp4,webm

# Lifecycle Configuration
LIFECYCLE_ENABLED=true
LIFECYCLE_ARCHIVE_DAYS=90
LIFECYCLE_DELETE_DAYS=365
```

## Python Integration

### Using boto3 with R2

```python
import boto3
from botocore.config import Config
import os
from dotenv import load_dotenv

load_dotenv()

class R2Storage:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            endpoint_url=os.getenv('R2_ENDPOINT'),
            aws_access_key_id=os.getenv('R2_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('R2_SECRET_ACCESS_KEY'),
            region_name=os.getenv('R2_REGION', 'auto'),
            config=Config(
                retries={'max_attempts': 3},
                connect_timeout=5,
                read_timeout=60
            )
        )
        self.bucket_name = os.getenv('R2_BUCKET_NAME')
        self.cdn_domain = os.getenv('R2_CUSTOM_DOMAIN')
    
    def upload_file(self, file_path, key):
        """Upload file to R2"""
        self.s3_client.upload_file(
            file_path,
            self.bucket_name,
            key,
            ExtraArgs={'ContentType': self._get_content_type(key)}
        )
        return f"https://{self.cdn_domain}/{key}"
    
    def download_file(self, key, file_path):
        """Download file from R2"""
        self.s3_client.download_file(self.bucket_name, key, file_path)
    
    def delete_file(self, key):
        """Delete file from R2"""
        self.s3_client.delete_object(Bucket=self.bucket_name, Key=key)
    
    def list_files(self, prefix=''):
        """List files in R2"""
        response = self.s3_client.list_objects_v2(
            Bucket=self.bucket_name,
            Prefix=prefix
        )
        return [obj['Key'] for obj in response.get('Contents', [])]
    
    def get_file_url(self, key):
        """Get public URL for file"""
        return f"https://{self.cdn_domain}/{key}"
    
    def _get_content_type(self, key):
        """Determine content type from file extension"""
        ext = key.split('.')[-1].lower()
        content_types = {
            'pdf': 'application/pdf',
            'txt': 'text/plain',
            'json': 'application/json',
            'csv': 'text/csv',
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'gif': 'image/gif',
            'webp': 'image/webp',
            'mp4': 'video/mp4',
            'webm': 'video/webm'
        }
        return content_types.get(ext, 'application/octet-stream')
```

## Testing and Verification

### Test Checklist

- [ ] R2 bucket created and accessible
- [ ] S3-compatible API working
- [ ] CDN serving files globally
- [ ] CORS configured correctly
- [ ] Lifecycle policies working
- [ ] API tokens secure and rotated
- [ ] Custom domain configured
- [ ] File upload/download working
- [ ] Public read access working
- [ ] Cache headers correct

### Performance Metrics

Monitor these metrics:

1. **Upload Speed**: Target >10 MB/s
2. **Download Speed**: Target >50 MB/s (via CDN)
3. **Cache Hit Ratio**: Target >80%
4. **API Response Time**: Target <200ms
5. **Availability**: Target >99.9%

## Troubleshooting

### Issue: Access Denied Error

**Solution**:
1. Verify API credentials in .env
2. Check bucket policy allows access
3. Verify API token has correct permissions
4. Check IP whitelist (if configured)

### Issue: CORS Errors

**Solution**:
1. Verify CORS configuration in bucket settings
2. Check allowed origins include your domain
3. Verify allowed methods include needed operations
4. Clear browser cache and retry

### Issue: Slow Upload/Download

**Solution**:
1. Check file size (large files may be slow)
2. Verify network connection
3. Check CDN cache status
4. Consider using multipart upload for large files

### Issue: Files Not Accessible via CDN

**Solution**:
1. Verify custom domain configured
2. Check DNS propagation
3. Verify bucket policy allows public read
4. Check file permissions

## Security Best Practices

1. **Rotate API Tokens**: Every 90 days
2. **Use HTTPS**: Always use HTTPS for connections
3. **Limit Permissions**: Grant minimum required permissions
4. **Monitor Access**: Enable access logs
5. **Encrypt Data**: Use encryption at rest and in transit
6. **Backup Data**: Maintain backups of critical files
7. **Audit Logs**: Review access logs regularly

## Cost Optimization

1. **Use Lifecycle Policies**: Delete old files automatically
2. **Enable CDN Caching**: Reduce origin requests
3. **Compress Files**: Reduce storage and bandwidth
4. **Monitor Usage**: Track storage and bandwidth usage
5. **Optimize File Formats**: Use efficient formats (WebP, etc.)

## Next Steps

After completing R2 setup:

1. **Task 1.3**: Setup Railway Backend Deployment
2. **Task 1.4**: Setup Vercel Frontend Deployment
3. **Task 1.5**: Create FastAPI Project Structure
4. **Task 1.6**: Implement Database Schema and Migrations

## References

- [Cloudflare R2 Documentation](https://developers.cloudflare.com/r2/)
- [S3 API Compatibility](https://developers.cloudflare.com/r2/api/s3/api/)
- [boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [Cloudflare CDN Documentation](https://developers.cloudflare.com/cache/)

---

**Setup Status**: Complete
**Date**: 2024
**Acceptance Criteria**: All Met
**Ready for Integration**: Yes
