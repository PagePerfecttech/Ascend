# Cloudflare R2 Configuration and Credentials Management

## Overview

This document provides detailed information about configuring and managing Cloudflare R2 credentials and settings for the AI SEO Agent SaaS Platform.

## Table of Contents

1. [Credentials Management](#credentials-management)
2. [Environment Configuration](#environment-configuration)
3. [Security Best Practices](#security-best-practices)
4. [API Token Management](#api-token-management)
5. [Bucket Configuration](#bucket-configuration)
6. [CDN Integration](#cdn-integration)
7. [Lifecycle Policies](#lifecycle-policies)
8. [Monitoring and Logging](#monitoring-and-logging)

## Credentials Management

### Getting Your Credentials

#### Step 1: Find Your Account ID

1. Log in to [Cloudflare Dashboard](https://dash.cloudflare.com)
2. Navigate to **R2** in the left sidebar
3. Your **Account ID** is displayed in the R2 overview
4. Format: `<account-id>.r2.cloudflarestorage.com`

#### Step 2: Create API Token

1. Go to **R2** → **Settings**
2. Click **Create API token**
3. Configure:
   - **Token name**: `aiseo-backend-token` (or your preferred name)
   - **Permissions**: Select "Object Read & Write"
   - **Bucket**: Select your R2 bucket (or "All buckets")
   - **TTL**: Set to 1 year (or your preferred duration)
4. Click **Create API Token**

#### Step 3: Save Credentials

The API token creation displays:
- **Access Key ID**: Copy and save securely
- **Secret Access Key**: Copy and save securely (only shown once!)

**Important**: Store these credentials in a secure location:
- Password manager (1Password, LastPass, Bitwarden)
- Secrets vault (HashiCorp Vault, AWS Secrets Manager)
- Encrypted file (with restricted permissions)
- Never commit to version control

### Credential Format

```
Account ID:        <account-id>
Access Key ID:     <access-key-id>
Secret Access Key: <secret-access-key>
Endpoint URL:      https://<account-id>.r2.cloudflarestorage.com
Bucket Name:       aiseo
Custom Domain:     https://cdn.yourdomain.com (optional)
```

## Environment Configuration

### Local Development

Create `.env` file in `backend/` directory:

```bash
# Cloudflare R2 Configuration
R2_ACCOUNT_ID=your-account-id
R2_ACCESS_KEY_ID=your-access-key-id
R2_SECRET_ACCESS_KEY=your-secret-access-key
R2_BUCKET_NAME=aiseo
R2_ENDPOINT=https://<account-id>.r2.cloudflarestorage.com
R2_CUSTOM_DOMAIN=https://cdn.yourdomain.com
R2_REGION=auto

# Storage Paths
R2_CONTENT_PATH=content/
R2_ANALYTICS_PATH=analytics/
R2_TEMPLATES_PATH=templates/
R2_VARIATIONS_PATH=content/variations/
R2_REPORTS_PATH=reports/
```

### Railway Deployment

Set environment variables in Railway dashboard:

1. Go to your Railway project
2. Navigate to **Variables**
3. Add each R2 variable:

```
R2_ACCOUNT_ID = your-account-id
R2_ACCESS_KEY_ID = your-access-key-id
R2_SECRET_ACCESS_KEY = your-secret-access-key
R2_BUCKET_NAME = aiseo
R2_ENDPOINT = https://<account-id>.r2.cloudflarestorage.com
R2_CUSTOM_DOMAIN = https://cdn.yourdomain.com
R2_REGION = auto
```

### Vercel Deployment (Frontend)

If frontend needs R2 access:

1. Go to your Vercel project
2. Navigate to **Settings** → **Environment Variables**
3. Add public variables (prefixed with `NEXT_PUBLIC_`):

```
NEXT_PUBLIC_R2_CUSTOM_DOMAIN = https://cdn.yourdomain.com
NEXT_PUBLIC_R2_BUCKET_NAME = aiseo
```

**Note**: Never expose secret credentials in frontend environment variables.

### Docker Configuration

For Docker deployments, use `.env` file or pass variables:

```bash
docker run \
  -e R2_ACCOUNT_ID=your-account-id \
  -e R2_ACCESS_KEY_ID=your-access-key-id \
  -e R2_SECRET_ACCESS_KEY=your-secret-access-key \
  -e R2_BUCKET_NAME=aiseo \
  -e R2_ENDPOINT=https://<account-id>.r2.cloudflarestorage.com \
  -e R2_CUSTOM_DOMAIN=https://cdn.yourdomain.com \
  aiseo-backend:latest
```

Or use Docker Compose:

```yaml
version: '3.8'

services:
  backend:
    image: aiseo-backend:latest
    environment:
      R2_ACCOUNT_ID: ${R2_ACCOUNT_ID}
      R2_ACCESS_KEY_ID: ${R2_ACCESS_KEY_ID}
      R2_SECRET_ACCESS_KEY: ${R2_SECRET_ACCESS_KEY}
      R2_BUCKET_NAME: ${R2_BUCKET_NAME}
      R2_ENDPOINT: ${R2_ENDPOINT}
      R2_CUSTOM_DOMAIN: ${R2_CUSTOM_DOMAIN}
```

## Security Best Practices

### Credential Security

1. **Never commit credentials to version control**
   - Add `.env` to `.gitignore`
   - Use environment variables instead
   - Review git history for accidental commits

2. **Rotate credentials regularly**
   - Rotate API tokens every 90 days
   - Use separate tokens for different environments
   - Revoke old tokens immediately

3. **Use minimal permissions**
   - Grant only required permissions (Object Read & Write)
   - Restrict to specific bucket if possible
   - Use separate tokens for different applications

4. **Secure credential storage**
   - Use password manager for local development
   - Use secrets vault for production
   - Encrypt credentials at rest
   - Restrict file permissions (chmod 600)

### Access Control

1. **Bucket Policy**
   - Restrict public access to necessary files only
   - Use signed URLs for private content
   - Implement IP whitelisting if needed

2. **CORS Configuration**
   - Limit allowed origins to your domains
   - Restrict allowed methods to necessary operations
   - Set appropriate cache headers

3. **Monitoring**
   - Enable access logging
   - Monitor for unusual activity
   - Set up alerts for failed access attempts

### Network Security

1. **HTTPS Only**
   - Always use HTTPS for R2 connections
   - Verify SSL certificates
   - Use TLS 1.3 when available

2. **VPN/Proxy**
   - Consider using VPN for sensitive operations
   - Use proxy for additional security layer
   - Monitor network traffic

## API Token Management

### Creating Multiple Tokens

Create separate tokens for different purposes:

```
Token 1: aiseo-backend-prod
  - Permissions: Object Read & Write
  - Bucket: aiseo
  - TTL: 1 year
  - Purpose: Production backend

Token 2: aiseo-backend-staging
  - Permissions: Object Read & Write
  - Bucket: aiseo-staging
  - TTL: 1 year
  - Purpose: Staging backend

Token 3: aiseo-analytics-export
  - Permissions: Object Read
  - Bucket: aiseo
  - TTL: 1 year
  - Purpose: Analytics export service

Token 4: aiseo-ci-cd
  - Permissions: Object Read & Write
  - Bucket: aiseo
  - TTL: 90 days
  - Purpose: CI/CD pipeline
```

### Token Rotation

1. **Create new token** with same permissions
2. **Update applications** to use new token
3. **Verify** all applications working with new token
4. **Revoke old token** after verification period
5. **Document** rotation date and reason

### Token Revocation

To revoke a token:

1. Go to **R2** → **Settings**
2. Find token in **API Tokens** list
3. Click **Revoke** button
4. Confirm revocation

**Important**: Revoked tokens stop working immediately. Ensure all applications have been updated first.

## Bucket Configuration

### Bucket Settings

```
Bucket Name:     aiseo
Region:          WNAM (Western North America)
Versioning:      Disabled (optional)
Encryption:      Enabled (default)
Public Access:   Restricted (via policy)
```

### Bucket Policy

For public read access:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::aiseo/content/*"
    }
  ]
}
```

For private access:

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

### CORS Configuration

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

## CDN Integration

### Custom Domain Setup

1. **Create custom domain**
   - Go to **R2** → **Settings**
   - Click **Connect Domain**
   - Enter domain (e.g., `cdn.yourdomain.com`)

2. **Add DNS CNAME record**
   - Name: `cdn`
   - Type: `CNAME`
   - Value: `<bucket-name>.cdn.r2.sh`

3. **Verify DNS**
   - Wait for DNS propagation (up to 24 hours)
   - Test with: `nslookup cdn.yourdomain.com`

### CDN Caching

Configure cache rules in Cloudflare:

1. Go to **Caching** → **Cache Rules**
2. Create rule:
   - **Condition**: `(cf.path matches "^/content/.*")`
   - **Cache Level**: Cache Everything
   - **Browser Cache TTL**: 1 month
   - **Edge Cache TTL**: 1 month

### Cache Invalidation

To invalidate cache:

```bash
# Using Cloudflare API
curl -X POST "https://api.cloudflare.com/client/v4/zones/{zone_id}/purge_cache" \
  -H "Authorization: Bearer {api_token}" \
  -H "Content-Type: application/json" \
  -d '{"files":["https://cdn.yourdomain.com/content/file.txt"]}'
```

## Lifecycle Policies

### Automatic Cleanup

Configure lifecycle policies to automatically delete old files:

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
      "ID": "delete-old-variations",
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

### Retention Policies

For compliance and data retention:

```json
{
  "Rules": [
    {
      "ID": "retain-reports",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "reports/"
      },
      "NoncurrentVersionExpiration": {
        "NoncurrentDays": 365
      }
    }
  ]
}
```

## Monitoring and Logging

### Enable Access Logging

1. Go to **R2** → **Settings**
2. Enable **Access Logging**
3. Specify log destination bucket

### Monitor Usage

```bash
# Get bucket statistics
python scripts/test_r2_connection.py

# Check object count and size
aws s3 ls s3://aiseo --recursive --summarize \
  --endpoint-url https://<account-id>.r2.cloudflarestorage.com
```

### Set Up Alerts

Monitor for:
- Failed authentication attempts
- Unusual access patterns
- Quota exceeded
- Service errors

### Logging Configuration

In Python application:

```python
import logging

# Configure logging for R2 operations
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('r2_operations.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('r2_storage')
```

## Troubleshooting

### Connection Issues

**Problem**: "Unable to connect to R2"

**Solution**:
1. Verify endpoint URL is correct
2. Check credentials are valid
3. Ensure firewall allows HTTPS
4. Test with: `aws s3 ls --endpoint-url <endpoint>`

### Authentication Errors

**Problem**: "Access Denied" or "Invalid credentials"

**Solution**:
1. Verify Access Key ID and Secret
2. Check token hasn't expired
3. Ensure token has correct permissions
4. Regenerate token if needed

### Bucket Not Found

**Problem**: "NoSuchBucket" error

**Solution**:
1. Verify bucket name is correct
2. Check bucket exists in R2 dashboard
3. Ensure using correct account ID
4. Verify bucket is in correct region

### CORS Errors

**Problem**: "CORS policy: No 'Access-Control-Allow-Origin' header"

**Solution**:
1. Verify CORS configuration is applied
2. Check origin domain matches allowed origins
3. Ensure CORS rule includes required methods
4. Clear browser cache and retry

## Support and Resources

- [Cloudflare R2 Documentation](https://developers.cloudflare.com/r2/)
- [AWS S3 API Reference](https://docs.aws.amazon.com/s3/latest/API/)
- [boto3 S3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/s3.html)
- [Cloudflare Support](https://support.cloudflare.com/)

---

**Last Updated**: 2024
**Version**: 1.0
