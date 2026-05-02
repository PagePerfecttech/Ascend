# Cloudflare R2 Integration Examples

This document provides practical examples for integrating Cloudflare R2 storage into the AI SEO Agent SaaS Platform using Python and boto3.

## Table of Contents

1. [Basic Setup](#basic-setup)
2. [File Operations](#file-operations)
3. [Content Management](#content-management)
4. [Analytics Storage](#analytics-storage)
5. [Link Building Templates](#link-building-templates)
6. [Error Handling](#error-handling)
7. [Advanced Usage](#advanced-usage)

## Basic Setup

### Initialize R2 Storage Service

```python
from app.services.storage import R2StorageService

# Initialize with environment variables
storage = R2StorageService()

# Or initialize with explicit credentials
storage = R2StorageService(
    account_id="your-account-id",
    access_key_id="your-access-key",
    secret_access_key="your-secret-key",
    bucket_name="aiseo",
    endpoint_url="https://<account-id>.r2.cloudflarestorage.com",
    custom_domain="https://cdn.yourdomain.com"
)

# Health check
if storage.health_check():
    print("R2 connection is healthy")
else:
    print("R2 connection failed")
```

## File Operations

### Upload a File

```python
# Upload a local file
result = storage.upload_file(
    file_path="/path/to/local/file.txt",
    key="content/blog-posts/my-post.txt",
    content_type="text/plain",
    metadata={
        "author": "AI Agent",
        "created_date": "2024-01-15"
    },
    public=True  # Make publicly accessible
)

print(f"Upload successful: {result['url']}")
```

### Upload from File Object

```python
from io import BytesIO

# Upload from file object
file_content = b"Generated blog content..."
file_obj = BytesIO(file_content)

result = storage.upload_fileobj(
    file_obj=file_obj,
    key="content/blog-posts/generated-post.md",
    content_type="text/markdown",
    metadata={
        "type": "blog_post",
        "keywords": "SEO, optimization"
    }
)

print(f"Upload successful: {result['url']}")
```

### Download a File

```python
# Download file to local path
result = storage.download_file(
    key="content/blog-posts/my-post.txt",
    file_path="/path/to/save/file.txt"
)

print(f"Downloaded {result['file_size']} bytes")
```

### Download to File Object

```python
from io import BytesIO

# Download to file object
file_obj = BytesIO()

result = storage.download_fileobj(
    key="content/blog-posts/my-post.txt",
    file_obj=file_obj
)

# Read content
content = file_obj.getvalue()
print(f"Downloaded {len(content)} bytes")
```

### Delete a File

```python
# Delete single file
result = storage.delete_file(key="content/blog-posts/old-post.txt")
print(f"File deleted: {result['key']}")

# Delete multiple files
keys_to_delete = [
    "content/blog-posts/old-post-1.txt",
    "content/blog-posts/old-post-2.txt",
    "content/blog-posts/old-post-3.txt"
]

result = storage.delete_files(keys=keys_to_delete)
print(f"Deleted {result['deleted']} files, {result['errors']} errors")
```

### List Objects

```python
# List all objects
result = storage.list_objects()
for obj in result['objects']:
    print(f"{obj['key']} - {obj['size']} bytes")

# List objects with prefix
result = storage.list_objects(prefix="content/blog-posts/")
print(f"Found {result['count']} blog posts")

# List with limit
result = storage.list_objects(prefix="analytics/", max_keys=100)
```

### Get Object Metadata

```python
# Get metadata for an object
result = storage.get_object_metadata(key="content/blog-posts/my-post.txt")

metadata = result['metadata']
print(f"Size: {metadata['size']} bytes")
print(f"Type: {metadata['content_type']}")
print(f"Modified: {metadata['modified']}")
print(f"Custom metadata: {metadata['metadata']}")
```

### Get Object URL

```python
# Get public URL (if custom domain configured)
url = storage.get_object_url(key="content/blog-posts/my-post.txt")
print(f"Public URL: {url}")

# Get signed URL (expires in 24 hours)
url = storage.get_object_url(
    key="analytics/private-report.pdf",
    expiration_hours=24
)
print(f"Signed URL: {url}")
```

### Copy Objects

```python
# Copy object within bucket
result = storage.copy_object(
    source_key="content/blog-posts/original.txt",
    destination_key="content/blog-posts/backup.txt",
    metadata={
        "type": "backup",
        "backup_date": "2024-01-15"
    }
)

print(f"Copied from {result['source_key']} to {result['destination_key']}")
```

## Content Management

### Store Generated Blog Content

```python
from datetime import datetime

def store_blog_content(
    goal_id: str,
    content: str,
    title: str,
    keywords: list,
    variations: list = None
):
    """Store generated blog content in R2."""
    
    # Main content
    timestamp = datetime.utcnow().isoformat()
    key = f"content/blog-posts/{goal_id}/{timestamp}.md"
    
    result = storage.upload_fileobj(
        file_obj=BytesIO(content.encode()),
        key=key,
        content_type="text/markdown",
        metadata={
            "goal_id": goal_id,
            "title": title,
            "keywords": ",".join(keywords),
            "created_at": timestamp,
            "type": "blog_post"
        },
        public=True
    )
    
    stored_content = {
        "main": result['url'],
        "variations": []
    }
    
    # Store variations
    if variations:
        for i, variation in enumerate(variations):
            var_key = f"content/variations/{goal_id}/{timestamp}-v{i+1}.md"
            var_result = storage.upload_fileobj(
                file_obj=BytesIO(variation.encode()),
                key=var_key,
                content_type="text/markdown",
                metadata={
                    "goal_id": goal_id,
                    "variation_number": str(i + 1),
                    "created_at": timestamp
                },
                public=True
            )
            stored_content["variations"].append(var_result['url'])
    
    return stored_content

# Usage
content = "# My Blog Post\n\nThis is generated content..."
variations = [
    "# Alternative Title\n\nVariation 1...",
    "# Another Title\n\nVariation 2..."
]

urls = store_blog_content(
    goal_id="goal-123",
    content=content,
    title="My Blog Post",
    keywords=["SEO", "optimization"],
    variations=variations
)

print(f"Main content: {urls['main']}")
print(f"Variations: {urls['variations']}")
```

### Retrieve Blog Content

```python
def retrieve_blog_content(goal_id: str, timestamp: str):
    """Retrieve blog content from R2."""
    
    key = f"content/blog-posts/{goal_id}/{timestamp}.md"
    
    file_obj = BytesIO()
    storage.download_fileobj(key=key, file_obj=file_obj)
    
    content = file_obj.getvalue().decode()
    return content

# Usage
content = retrieve_blog_content(
    goal_id="goal-123",
    timestamp="2024-01-15T10:30:00"
)
print(content)
```

## Analytics Storage

### Store Analytics Reports

```python
import json
from datetime import datetime

def store_analytics_report(
    goal_id: str,
    report_data: dict,
    report_type: str = "daily"
):
    """Store analytics report in R2."""
    
    timestamp = datetime.utcnow().isoformat()
    key = f"analytics/{goal_id}/{report_type}/{timestamp}.json"
    
    # Convert report to JSON
    report_json = json.dumps(report_data, indent=2)
    
    result = storage.upload_fileobj(
        file_obj=BytesIO(report_json.encode()),
        key=key,
        content_type="application/json",
        metadata={
            "goal_id": goal_id,
            "report_type": report_type,
            "created_at": timestamp
        },
        public=False  # Keep analytics private
    )
    
    return result['url']

# Usage
report_data = {
    "goal_id": "goal-123",
    "date": "2024-01-15",
    "metrics": {
        "organic_traffic": 1250,
        "rankings": {
            "keyword-1": 5,
            "keyword-2": 12
        },
        "backlinks": 45
    }
}

url = store_analytics_report(
    goal_id="goal-123",
    report_data=report_data,
    report_type="daily"
)

print(f"Report stored: {url}")
```

### Export Analytics Data

```python
def export_analytics_data(goal_id: str, start_date: str, end_date: str):
    """Export analytics data for a date range."""
    
    # List all analytics files for goal
    result = storage.list_objects(prefix=f"analytics/{goal_id}/")
    
    # Filter by date range
    analytics_files = []
    for obj in result['objects']:
        # Parse date from key
        # Format: analytics/{goal_id}/{report_type}/{timestamp}.json
        parts = obj['key'].split('/')
        if len(parts) >= 4:
            timestamp = parts[3].replace('.json', '')
            if start_date <= timestamp <= end_date:
                analytics_files.append(obj['key'])
    
    # Download and aggregate data
    aggregated_data = []
    for key in analytics_files:
        file_obj = BytesIO()
        storage.download_fileobj(key=key, file_obj=file_obj)
        data = json.loads(file_obj.getvalue().decode())
        aggregated_data.append(data)
    
    return aggregated_data

# Usage
data = export_analytics_data(
    goal_id="goal-123",
    start_date="2024-01-01T00:00:00",
    end_date="2024-01-31T23:59:59"
)

print(f"Exported {len(data)} analytics records")
```

## Link Building Templates

### Store Outreach Templates

```python
def store_outreach_template(
    template_name: str,
    template_content: str,
    category: str = "general"
):
    """Store outreach template in R2."""
    
    key = f"templates/outreach/{category}/{template_name}.txt"
    
    result = storage.upload_fileobj(
        file_obj=BytesIO(template_content.encode()),
        key=key,
        content_type="text/plain",
        metadata={
            "category": category,
            "template_name": template_name,
            "created_at": datetime.utcnow().isoformat()
        }
    )
    
    return result['url']

# Usage
template = """
Subject: Guest Post Opportunity - {site_name}

Hi {contact_name},

I've been following your blog and really enjoyed your recent article on {topic}.

I'd like to contribute a guest post on {guest_topic} that would complement your existing content.

Best regards,
{sender_name}
"""

url = store_outreach_template(
    template_name="guest-post-pitch",
    template_content=template,
    category="guest-posting"
)

print(f"Template stored: {url}")
```

### Retrieve and Use Templates

```python
def get_outreach_template(template_name: str, category: str = "general"):
    """Retrieve outreach template from R2."""
    
    key = f"templates/outreach/{category}/{template_name}.txt"
    
    file_obj = BytesIO()
    storage.download_fileobj(key=key, file_obj=file_obj)
    
    template = file_obj.getvalue().decode()
    return template

def personalize_template(template: str, variables: dict):
    """Personalize template with variables."""
    
    personalized = template
    for key, value in variables.items():
        personalized = personalized.replace(f"{{{key}}}", value)
    
    return personalized

# Usage
template = get_outreach_template(
    template_name="guest-post-pitch",
    category="guest-posting"
)

personalized = personalize_template(
    template=template,
    variables={
        "site_name": "TechBlog.com",
        "contact_name": "John",
        "topic": "SEO optimization",
        "guest_topic": "Advanced SEO Techniques",
        "sender_name": "Jane"
    }
)

print(personalized)
```

### Store Link Tracking Data

```python
def store_link_tracking_data(
    goal_id: str,
    link_data: dict
):
    """Store link tracking data in R2."""
    
    timestamp = datetime.utcnow().isoformat()
    key = f"link-tracking/{goal_id}/{timestamp}.json"
    
    link_json = json.dumps(link_data, indent=2)
    
    result = storage.upload_fileobj(
        file_obj=BytesIO(link_json.encode()),
        key=key,
        content_type="application/json",
        metadata={
            "goal_id": goal_id,
            "created_at": timestamp
        }
    )
    
    return result['url']

# Usage
link_data = {
    "goal_id": "goal-123",
    "links": [
        {
            "source_url": "https://example.com/article",
            "target_url": "https://yourdomain.com",
            "anchor_text": "SEO optimization",
            "status": "acquired",
            "date_acquired": "2024-01-15"
        }
    ]
}

url = store_link_tracking_data(
    goal_id="goal-123",
    link_data=link_data
)

print(f"Link tracking data stored: {url}")
```

## Error Handling

### Comprehensive Error Handling

```python
from botocore.exceptions import ClientError

def safe_upload_file(file_path: str, key: str):
    """Upload file with comprehensive error handling."""
    
    try:
        result = storage.upload_file(
            file_path=file_path,
            key=key,
            content_type="text/plain"
        )
        print(f"Upload successful: {result['url']}")
        return result
    
    except FileNotFoundError as e:
        print(f"Local file not found: {e}")
        return None
    
    except ClientError as e:
        error_code = e.response['Error']['Code']
        
        if error_code == 'NoSuchBucket':
            print("R2 bucket does not exist")
        elif error_code == 'AccessDenied':
            print("Access denied - check credentials")
        elif error_code == 'ServiceUnavailable':
            print("R2 service temporarily unavailable")
        else:
            print(f"R2 error: {error_code}")
        
        return None
    
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None

# Usage
result = safe_upload_file(
    file_path="/path/to/file.txt",
    key="content/file.txt"
)
```

### Retry Logic

```python
import time
from functools import wraps

def retry_on_failure(max_attempts: int = 3, delay: float = 1.0):
    """Decorator for retrying failed operations."""
    
    def decorator(func):
        def wrapper(*args, **kwargs):
            attempt = 0
            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempt += 1
                    if attempt >= max_attempts:
                        raise
                    print(f"Attempt {attempt} failed, retrying in {delay}s...")
                    time.sleep(delay)
                    delay *= 2  # Exponential backoff
        return wrapper
    return decorator

@retry_on_failure(max_attempts=3, delay=1.0)
def upload_with_retry(file_path: str, key: str):
    """Upload file with automatic retry."""
    return storage.upload_file(file_path=file_path, key=key)

# Usage
result = upload_with_retry(
    file_path="/path/to/file.txt",
    key="content/file.txt"
)
```

## Advanced Usage

### Batch Operations

```python
def batch_upload_files(file_paths: list, prefix: str):
    """Upload multiple files in batch."""
    
    results = {
        "successful": [],
        "failed": []
    }
    
    for file_path in file_paths:
        try:
            filename = os.path.basename(file_path)
            key = f"{prefix}/{filename}"
            
            result = storage.upload_file(
                file_path=file_path,
                key=key
            )
            
            results["successful"].append({
                "file": filename,
                "url": result['url']
            })
        
        except Exception as e:
            results["failed"].append({
                "file": filename,
                "error": str(e)
            })
    
    return results

# Usage
files = [
    "/path/to/file1.txt",
    "/path/to/file2.txt",
    "/path/to/file3.txt"
]

results = batch_upload_files(
    file_paths=files,
    prefix="content/batch-upload"
)

print(f"Successful: {len(results['successful'])}")
print(f"Failed: {len(results['failed'])}")
```

### Bucket Statistics and Monitoring

```python
def get_bucket_usage_report():
    """Get comprehensive bucket usage report."""
    
    stats = storage.get_bucket_stats()
    
    report = {
        "bucket": stats['bucket'],
        "total_objects": stats['object_count'],
        "total_size_gb": stats['total_size_gb'],
        "total_size_mb": stats['total_size_mb'],
        "average_object_size_kb": (
            stats['total_size_bytes'] / stats['object_count'] / 1024
            if stats['object_count'] > 0 else 0
        ),
        "timestamp": stats['timestamp']
    }
    
    return report

# Usage
report = get_bucket_usage_report()
print(f"Bucket: {report['bucket']}")
print(f"Objects: {report['total_objects']}")
print(f"Total Size: {report['total_size_gb']} GB")
print(f"Avg Object Size: {report['average_object_size_kb']:.2f} KB")
```

### Monitoring and Logging

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def monitored_upload(file_path: str, key: str):
    """Upload with monitoring and logging."""
    
    logger.info(f"Starting upload: {file_path} -> {key}")
    
    try:
        result = storage.upload_file(
            file_path=file_path,
            key=key
        )
        
        logger.info(f"Upload successful: {result['url']}")
        return result
    
    except Exception as e:
        logger.error(f"Upload failed: {e}", exc_info=True)
        raise

# Usage
monitored_upload(
    file_path="/path/to/file.txt",
    key="content/file.txt"
)
```

## Integration with FastAPI

### FastAPI Endpoint for File Upload

```python
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

app = FastAPI()

@app.post("/api/v1/content/upload")
async def upload_content(
    file: UploadFile = File(...),
    goal_id: str = None
):
    """Upload content file to R2."""
    
    try:
        # Read file content
        content = await file.read()
        
        # Generate key
        timestamp = datetime.utcnow().isoformat()
        key = f"content/{goal_id}/{timestamp}/{file.filename}"
        
        # Upload to R2
        from io import BytesIO
        result = storage.upload_fileobj(
            file_obj=BytesIO(content),
            key=key,
            content_type=file.content_type
        )
        
        return JSONResponse({
            "success": True,
            "url": result['url'],
            "key": result['key']
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/content/{goal_id}")
async def list_content(goal_id: str):
    """List content files for a goal."""
    
    try:
        result = storage.list_objects(prefix=f"content/{goal_id}/")
        
        return JSONResponse({
            "success": True,
            "objects": result['objects'],
            "count": result['count']
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

**Last Updated**: 2024
**Version**: 1.0
