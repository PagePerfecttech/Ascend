# Cloudflare R2 Configuration Reference

## Account Information

| Property | Value |
|----------|-------|
| Account ID | `4ab691f283d3b63c6ce3a49e4f33f298` |
| Bucket Name | `aiseo` |
| Region | `auto` |
| Created | 2024 |

## Endpoints

| Endpoint Type | URL |
|---------------|-----|
| S3 API Endpoint | `https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com` |
| CDN Domain | `https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev` |

## API Credentials

### Access Keys

| Credential | Location | Notes |
|-----------|----------|-------|
| Access Key ID | `.env` as `R2_ACCESS_KEY_ID` | Stored securely, never commit to git |
| Secret Access Key | `.env` as `R2_SECRET_ACCESS_KEY` | Stored securely, never commit to git |

### Credential Rotation

- **Rotation Schedule**: Every 90 days
- **Last Rotated**: [Date]
- **Next Rotation**: [Date + 90 days]

**Rotation Process**:
1. Generate new API token in Cloudflare dashboard
2. Update `.env` with new credentials
3. Deploy updated configuration
4. Verify new token works
5. Delete old token from dashboard

## Bucket Configuration

### Bucket Policies

**Public Read Access**:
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

**Status**: ✅ Enabled

### CORS Configuration

**Allowed Origins**:
- `http://localhost:3000` (Development)
- `http://localhost:5173` (Development)
- `https://yourdomain.com` (Production)

**Allowed Methods**:
- GET
- PUT
- POST
- DELETE
- HEAD

**Allowed Headers**: `*`

**Expose Headers**:
- ETag
- x-amz-version-id

**Max Age**: 3600 seconds

**Status**: ✅ Enabled

### Lifecycle Policies

| Rule | Prefix | Action | Days | Status |
|------|--------|--------|------|--------|
| Archive old content | `content/` | Delete | 90 | ✅ Enabled |
| Clean temporary files | `temp/` | Delete | 7 | ✅ Enabled |
| Archive analytics | `analytics/` | Delete | 365 | ✅ Enabled |

## CDN Configuration

### Cache Rules

| Rule | Path | Cache Level | Browser TTL | Edge TTL |
|------|------|-------------|-------------|----------|
| R2 Bucket | `pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/*` | Cache Everything | 1 hour | 24 hours |

**Status**: ✅ Enabled

### Cache Headers

```
Cache-Control: public, max-age=3600
CF-Cache-Status: HIT
```

## Folder Structure

```
aiseo/
├── content/                    # Blog posts and content
│   ├── blog-posts/
│   ├── variations/
│   └── media/
├── outreach/                   # Outreach templates and data
│   ├── templates/
│   ├── tracking/
│   └── campaigns/
├── analytics/                  # Analytics data and reports
│   ├── reports/
│   ├── exports/
│   └── metrics/
├── backlinks/                  # Backlink data
│   ├── profiles/
│   ├── opportunities/
│   └── tracking/
├── competitors/                # Competitor analysis
│   ├── analysis/
│   ├── reports/
│   └── data/
├── temp/                       # Temporary files
│   └── uploads/
└── archives/                   # Archived files
    └── [date]/
```

## Environment Variables

### Required Variables

```bash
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
```

### Optional Variables

```bash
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

## Usage Examples

### Python (boto3)

```python
import boto3
import os
from dotenv import load_dotenv

load_dotenv()

# Create S3 client
s3_client = boto3.client(
    's3',
    endpoint_url=os.getenv('R2_ENDPOINT'),
    aws_access_key_id=os.getenv('R2_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('R2_SECRET_ACCESS_KEY'),
    region_name='auto'
)

# Upload file
s3_client.upload_file(
    'local_file.txt',
    os.getenv('R2_BUCKET_NAME'),
    'remote/path/file.txt'
)

# Download file
s3_client.download_file(
    os.getenv('R2_BUCKET_NAME'),
    'remote/path/file.txt',
    'local_file.txt'
)

# List files
response = s3_client.list_objects_v2(
    Bucket=os.getenv('R2_BUCKET_NAME'),
    Prefix='content/'
)

# Delete file
s3_client.delete_object(
    Bucket=os.getenv('R2_BUCKET_NAME'),
    Key='remote/path/file.txt'
)
```

### AWS CLI

```bash
# Configure AWS CLI for R2
aws configure --profile r2
# Enter:
# AWS Access Key ID: [R2_ACCESS_KEY_ID]
# AWS Secret Access Key: [R2_SECRET_ACCESS_KEY]
# Default region: auto
# Default output format: json

# List buckets
aws s3 ls --profile r2 --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com

# Upload file
aws s3 cp local_file.txt s3://aiseo/remote/path/file.txt \
  --profile r2 \
  --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com

# Download file
aws s3 cp s3://aiseo/remote/path/file.txt local_file.txt \
  --profile r2 \
  --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com

# List files
aws s3 ls s3://aiseo/content/ \
  --profile r2 \
  --endpoint-url https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com \
  --recursive
```

### cURL

```bash
# Upload file
curl -X PUT \
  -H "Authorization: AWS4-HMAC-SHA256 ..." \
  --data-binary @local_file.txt \
  https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com/aiseo/remote/path/file.txt

# Download file
curl -o local_file.txt \
  https://pub-a2f11ee778134815bffcefd96650fcc0.r2.dev/remote/path/file.txt

# List files
curl -X GET \
  https://4ab691f283d3b63c6ce3a49e4f33f298.r2.cloudflarestorage.com/aiseo/?prefix=content/
```

## Monitoring and Metrics

### Key Metrics to Monitor

1. **Storage Usage**
   - Total objects: [Current count]
   - Total size: [Current size]
   - Growth rate: [Bytes/day]

2. **API Usage**
   - Requests/day: [Current rate]
   - Upload bandwidth: [Current rate]
   - Download bandwidth: [Current rate]

3. **CDN Performance**
   - Cache hit ratio: Target >80%
   - Average response time: Target <200ms
   - Bandwidth saved: [Current savings]

4. **Error Rates**
   - 4xx errors: Target <0.1%
   - 5xx errors: Target <0.01%

### Monitoring Tools

- **Cloudflare Dashboard**: Real-time metrics and analytics
- **CloudFlare API**: Programmatic access to metrics
- **Custom Scripts**: `scripts/r2_operations.py stats`

## Security Checklist

- [ ] API credentials stored in `.env` (not in code)
- [ ] `.env` file added to `.gitignore`
- [ ] Credentials never committed to git
- [ ] API token TTL set to 90 days
- [ ] Token rotation schedule established
- [ ] Bucket policy configured for public read
- [ ] CORS configured for allowed origins only
- [ ] SSL/TLS enabled for all connections
- [ ] Lifecycle policies configured
- [ ] Access logs enabled (optional)
- [ ] Regular security audits scheduled

## Troubleshooting

### Issue: Access Denied Error

**Symptoms**: `AccessDenied` or `InvalidAccessKeyId` errors

**Solutions**:
1. Verify API credentials in `.env`
2. Check API token has correct permissions
3. Verify API token is not expired
4. Check bucket policy allows access
5. Verify IP whitelist (if configured)

### Issue: CORS Errors

**Symptoms**: Browser console shows CORS errors

**Solutions**:
1. Verify CORS configuration in bucket settings
2. Check allowed origins include your domain
3. Verify allowed methods include needed operations
4. Clear browser cache and retry
5. Check preflight requests are allowed

### Issue: Slow Upload/Download

**Symptoms**: Upload/download speeds are slow

**Solutions**:
1. Check file size (large files may be slow)
2. Verify network connection
3. Check CDN cache status
4. Consider using multipart upload for large files
5. Check for network congestion

### Issue: Files Not Accessible via CDN

**Symptoms**: CDN URLs return 404 or 403

**Solutions**:
1. Verify custom domain configured
2. Check DNS propagation
3. Verify bucket policy allows public read
4. Check file permissions
5. Verify file exists in bucket

## Support and Resources

- **Cloudflare R2 Documentation**: https://developers.cloudflare.com/r2/
- **S3 API Compatibility**: https://developers.cloudflare.com/r2/api/s3/api/
- **boto3 Documentation**: https://boto3.amazonaws.com/v1/documentation/api/latest/
- **Cloudflare Support**: https://support.cloudflare.com/

## Related Documentation

- [R2 Setup Guide](./R2_SETUP_GUIDE.md)
- [R2 Credentials Checklist](./R2_CREDENTIALS_CHECKLIST.md)
- [Environment Configuration](../.env.example)

---

**Last Updated**: 2024
**Status**: ✅ Active
**Maintenance**: Quarterly review recommended
