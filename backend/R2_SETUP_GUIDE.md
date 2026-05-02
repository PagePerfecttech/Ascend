# Cloudflare R2 Storage Setup Guide

## Overview

This guide provides step-by-step instructions for setting up Cloudflare R2 (S3-compatible object storage) for the AI SEO Agent SaaS Platform. R2 is used to store:

- Generated blog content and variations (Requirement 11)
- Outreach templates and link tracking data (Requirement 12)
- Analytics data and reports for export (Requirement 19)

## Prerequisites

- Cloudflare account (free or paid)
- AWS CLI or boto3 (Python)
- Access to backend environment variables
- Basic understanding of S3/object storage concepts

## Step 1: Create Cloudflare R2 Bucket

### 1.1 Access Cloudflare Dashboard

1. Log in to [Cloudflare Dashboard](https://dash.cloudflare.com)
2. Navigate to **R2** in the left sidebar
3. Click **Create bucket**

### 1.2 Configure Bucket Settings

1. **Bucket Name**: Enter `aiseo` (or your preferred name)
2. **Region**: Select `WNAM` (Western North America) or your preferred region
3. Click **Create bucket**

### 1.3 Verify Bucket Creation

```bash
# List buckets using AWS CLI
aws s3 ls --endpoint-url https://<account-id>.r2.cloudflarestorage.com
```

## Step 2: Create API Tokens for Programmatic Access

### 2.1 Generate R2 API Token

1. In Cloudflare Dashboard, go to **R2** → **Settings**
2. Click **Create API token**
3. Configure token settings:
   - **Token name**: `aiseo-backend-token`
   - **Permissions**: Select "Object Read & Write"
   - **Bucket**: Select your R2 bucket
   - **TTL**: Set to 1 year (or your preferred duration)
4. Click **Create API Token**

### 2.2 Save Credentials

The API token creation will display:
- **Access Key ID**: Save this securely
- **Secret Access Key**: Save this securely (only shown once!)

**Important**: Store these credentials in a secure location (e.g., password manager, secrets vault)

### 2.3 Get Account ID and Endpoint

1. In R2 Settings, find your **Account ID**
2. Endpoint URL format: `https://<account-id>.r2.cloudflarestorage.com`

## Step 3: Configure Bucket Policies

### 3.1 Set Bucket Policy for Public Read Access

If you want to serve files publicly through CDN:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::aiseo/*"
    }
  ]
}
```

To apply this policy:

```bash
# Save policy to file
cat > bucket-policy.json << 'EOF'
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::aiseo/*"
    }
  ]
}
EOF

# Apply policy
aws s3api put-bucket-policy \
  --bucket aiseo \
  --policy file://bucket-policy.json \
  --endpoint-url https://<account-id>.r2.cloudflarestorage.com
```

### 3.2 Set Bucket Policy for Private Access (Recommended)

For private content (analytics data, templates):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::aiseo",
        "arn:aws:s3:::aiseo/*"
      ],
      "Condition": {
        "StringNotEquals": {
          "aws:PrincipalType": "AWS"
        }
      }
    }
  ]
}
```

## Step 4: Configure CORS

### 4.1 Set CORS Configuration

For frontend access to R2 files:

```json
{
  "CORSRules": [
    {
      "AllowedOrigins": [
        "https://yourdomain.com",
        "https://app.yourdomain.com",
        "http://localhost:3000",
        "http://localhost:5173"
      ],
      "AllowedMethods": ["GET", "PUT", "POST", "DELETE", "HEAD"],
      "AllowedHeaders": ["*"],
      "ExposeHeaders": ["ETag", "x-amz-version-id"],
      "MaxAgeSeconds": 3600
    }
  ]
}
```

### 4.2 Apply CORS Configuration

```bash
# Save CORS config to file
cat > cors-config.json << 'EOF'
{
  "CORSRules": [
    {
      "AllowedOrigins": [
        "https://yourdomain.com",
        "https://app.yourdomain.com",
        "http://localhost:3000",
        "http://localhost:5173"
      ],
      "AllowedMethods": ["GET", "PUT", "POST", "DELETE", "HEAD"],
      "AllowedHeaders": ["*"],
      "ExposeHeaders": ["ETag", "x-amz-version-id"],
      "MaxAgeSeconds": 3600
    }
  ]
}
EOF

# Apply CORS
aws s3api put-bucket-cors \
  --bucket aiseo \
  --cors-configuration file://cors-config.json \
  --endpoint-url https://<account-id>.r2.cloudflarestorage.com
```

## Step 5: Set Up CDN Integration

### 5.1 Create Custom Domain

1. In Cloudflare Dashboard, go to **R2** → **Settings**
2. Under **Custom Domains**, click **Connect Domain**
3. Enter your custom domain (e.g., `cdn.yourdomain.com`)
4. Add CNAME record to your DNS:
   - **Name**: `cdn`
   - **Type**: `CNAME`
   - **Value**: `<bucket-name>.cdn.r2.sh`

### 5.2 Configure CDN Caching

1. In Cloudflare Dashboard, go to **Caching** → **Cache Rules**
2. Create cache rule:
   - **Condition**: `(cf.path matches "^/content/.*")`
   - **Cache Level**: Cache Everything
   - **Browser Cache TTL**: 1 month
   - **Edge Cache TTL**: 1 month

### 5.3 Enable Compression

1. Go to **Speed** → **Optimization**
2. Enable **Brotli** compression
3. Enable **Gzip** compression

## Step 6: Set Up Lifecycle Policies

### 6.1 Configure Object Lifecycle

Lifecycle policies automatically delete old files:

```json
{
  "Rules": [
    {
      "ID": "delete-old-test-files",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "test/"
      },
      "Expiration": {
        "Days": 7
      }
    },
    {
      "ID": "delete-old-analytics",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "analytics/"
      },
      "Expiration": {
        "Days": 90
      }
    },
    {
      "ID": "delete-old-content-variations",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "content/variations/"
      },
      "Expiration": {
        "Days": 30
      }
    }
  ]
}
```

### 6.2 Apply Lifecycle Policy

```bash
# Save lifecycle config to file
cat > lifecycle-config.json << 'EOF'
{
  "Rules": [
    {
      "ID": "delete-old-test-files",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "test/"
      },
      "Expiration": {
        "Days": 7
      }
    },
    {
      "ID": "delete-old-analytics",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "analytics/"
      },
      "Expiration": {
        "Days": 90
      }
    },
    {
      "ID": "delete-old-content-variations",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "content/variations/"
      },
      "Expiration": {
        "Days": 30
      }
    }
  ]
}
EOF

# Apply lifecycle policy
aws s3api put-bucket-lifecycle-configuration \
  --bucket aiseo \
  --lifecycle-configuration file://lifecycle-config.json \
  --endpoint-url https://<account-id>.r2.cloudflarestorage.com
```

## Step 7: Environment Configuration

### 7.1 Update .env File

Add the following variables to your `.env` file:

```bash
# Cloudflare R2 Configuration
R2_ACCOUNT_ID=your-account-id
R2_ACCESS_KEY_ID=your-access-key-id
R2_SECRET_ACCESS_KEY=your-secret-access-key
R2_BUCKET_NAME=aiseo
R2_ENDPOINT=https://<account-id>.r2.cloudflarestorage.com
R2_CUSTOM_DOMAIN=https://cdn.yourdomain.com

# R2 Configuration Options
R2_REGION=auto
R2_SIGNATURE_VERSION=s3v4
R2_USE_SSL=true

# Content Storage Paths
R2_CONTENT_PATH=content/
R2_ANALYTICS_PATH=analytics/
R2_TEMPLATES_PATH=templates/
R2_VARIATIONS_PATH=content/variations/
R2_REPORTS_PATH=reports/
```

### 7.2 Update .env.example

Add R2 configuration to `.env.example` for documentation:

```bash
# Cloudflare R2 Configuration
R2_ACCOUNT_ID=your-account-id-here
R2_ACCESS_KEY_ID=your-access-key-id-here
R2_SECRET_ACCESS_KEY=your-secret-access-key-here
R2_BUCKET_NAME=aiseo
R2_ENDPOINT=https://<account-id>.r2.cloudflarestorage.com
R2_CUSTOM_DOMAIN=https://cdn.yourdomain.com
```

## Step 8: Test S3-Compatible API Access

### 8.1 Run Connection Test

```bash
# From backend directory
python scripts/test_r2_connection.py
```

Expected output:
```
============================================================
1. Environment Variables
============================================================
✓ R2_ACCOUNT_ID: your-account-id
✓ R2_ACCESS_KEY_ID: your-access-key-...
✓ R2_SECRET_ACCESS_KEY: ***
✓ R2_BUCKET_NAME: aiseo
✓ R2_ENDPOINT: https://...
✓ R2_CUSTOM_DOMAIN: https://...

============================================================
2. R2 Connection Test
============================================================
ℹ Connecting to R2...
✓ Listed buckets: aiseo
✓ Bucket 'aiseo' exists
✓ Bucket location: auto
✓ Bucket versioning: Not set
✓ Bucket contains 0 objects
✓ Bucket owner: your-account-id

============================================================
3. File Operations Test
============================================================
ℹ Uploading test file: test/connection-test.txt
✓ File uploaded successfully
ℹ Downloading test file: test/connection-test.txt
✓ File downloaded successfully (content verified)
✓ File metadata: 45 bytes, type: text/plain
✓ Public URL: https://cdn.yourdomain.com/test/connection-test.txt
ℹ Deleting test file: test/connection-test.txt
✓ File deleted successfully

============================================================
4. Bucket Policies Test
============================================================
✓ Bucket policy retrieved
✓ CORS configuration retrieved (1 rules)
  Rule 1: Origins=['https://yourdomain.com', ...], Methods=['GET', 'PUT', ...]

============================================================
5. Bucket Statistics
============================================================
✓ Object count: 0
✓ Total size: 0.0 MB (0.0 GB)

============================================================
Test Summary
============================================================
Total tests: 5
✓ Passed: 5
Detailed Results:
✓ Environment Variables
✓ R2 Connection
✓ File Operations
✓ Bucket Policies
✓ Bucket Statistics

All tests passed!
```

### 8.2 Manual Testing with AWS CLI

```bash
# List buckets
aws s3 ls --endpoint-url https://<account-id>.r2.cloudflarestorage.com

# Upload a file
aws s3 cp test.txt s3://aiseo/test/test.txt \
  --endpoint-url https://<account-id>.r2.cloudflarestorage.com

# Download a file
aws s3 cp s3://aiseo/test/test.txt test-downloaded.txt \
  --endpoint-url https://<account-id>.r2.cloudflarestorage.com

# List objects in bucket
aws s3 ls s3://aiseo/ --recursive \
  --endpoint-url https://<account-id>.r2.cloudflarestorage.com

# Delete a file
aws s3 rm s3://aiseo/test/test.txt \
  --endpoint-url https://<account-id>.r2.cloudflarestorage.com
```

## Step 9: Verify Configuration

### 9.1 Checklist

- [ ] R2 bucket created
- [ ] API token generated and saved securely
- [ ] Bucket policy configured
- [ ] CORS configuration applied
- [ ] Custom domain configured
- [ ] CDN caching enabled
- [ ] Lifecycle policies configured
- [ ] Environment variables set
- [ ] Connection test passed
- [ ] File operations working

### 9.2 Security Verification

- [ ] API token has minimal required permissions
- [ ] Bucket policy restricts access appropriately
- [ ] CORS origins limited to your domains
- [ ] Sensitive data encrypted in transit (HTTPS)
- [ ] Lifecycle policies configured for data cleanup
- [ ] Access logs enabled (optional but recommended)

## Troubleshooting

### Connection Issues

**Problem**: "Unable to connect to R2"

**Solution**:
1. Verify endpoint URL is correct
2. Check API credentials are valid
3. Ensure API token has R2 permissions
4. Verify firewall/network allows HTTPS connections

### Authentication Errors

**Problem**: "Access Denied" or "Invalid credentials"

**Solution**:
1. Verify Access Key ID and Secret Access Key
2. Check API token hasn't expired
3. Ensure token has correct permissions
4. Regenerate token if needed

### CORS Errors

**Problem**: "CORS policy: No 'Access-Control-Allow-Origin' header"

**Solution**:
1. Verify CORS configuration is applied
2. Check origin domain matches CORS allowed origins
3. Ensure CORS rule includes required methods
4. Clear browser cache and retry

### File Upload Issues

**Problem**: "Upload failed" or "Permission denied"

**Solution**:
1. Verify bucket exists
2. Check API token has write permissions
3. Ensure file path is valid
4. Check bucket isn't full (R2 has no size limits)

## Best Practices

### Security
- Rotate API tokens regularly (every 90 days)
- Use separate tokens for different applications
- Store credentials in secure vault (not in code)
- Enable access logging for audit trail
- Use HTTPS for all connections

### Performance
- Enable CDN caching for frequently accessed files
- Use appropriate cache TTLs
- Compress files before upload
- Use multipart upload for large files
- Implement retry logic with exponential backoff

### Cost Optimization
- Set lifecycle policies to delete old files
- Use appropriate storage class (R2 is already optimized)
- Monitor usage and costs
- Compress content to reduce storage
- Use CDN to reduce egress costs

### Reliability
- Implement error handling and retries
- Monitor R2 health and status
- Set up alerts for failures
- Maintain backups of critical data
- Test disaster recovery procedures

## Additional Resources

- [Cloudflare R2 Documentation](https://developers.cloudflare.com/r2/)
- [AWS S3 API Reference](https://docs.aws.amazon.com/s3/latest/API/)
- [boto3 S3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/s3.html)
- [Cloudflare R2 Pricing](https://www.cloudflare.com/products/r2/)

## Support

For issues or questions:
1. Check Cloudflare R2 documentation
2. Review error messages in logs
3. Test with AWS CLI to isolate issues
4. Contact Cloudflare support if needed

---

**Last Updated**: 2024
**Version**: 1.0
