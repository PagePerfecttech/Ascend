# Vercel Preview Deployments Guide

This guide provides detailed instructions for setting up and managing preview deployments in Vercel.

## Overview

Preview deployments are automatic deployments created for pull requests, allowing you to test changes before merging to production.

### Key Features

- **Automatic Deployment**: Every pull request gets a unique preview URL
- **Unique URLs**: Each preview has its own URL for testing
- **GitHub Integration**: Comments added to PRs with preview links
- **Automatic Cleanup**: Preview deployments deleted when PR is closed
- **Environment Variables**: Preview environment variables applied
- **Performance Metrics**: Web Vitals and performance data included

## Prerequisites

- Vercel project created and connected to GitHub
- GitHub repository with pull request workflow
- Vercel account with project access

## Enable Preview Deployments

### Step 1: Configure Git Settings

1. Go to Vercel Project Settings → Git
2. Verify "Deploy on Pull Request" is enabled
3. Configure preview branches (optional):
   - **Deploy on Pull Request**: Enabled
   - **Preview Branches**: develop, staging (optional)
   - **Automatic Cleanup**: Enabled (recommended)

### Step 2: Verify GitHub Integration

1. Go to GitHub repository → Settings → Webhooks
2. Verify Vercel webhook is present:
   - **Payload URL**: https://api.vercel.com/webhooks/github/...
   - **Events**: Pull request events
   - **Status**: Should show successful deliveries

### Step 3: Test Preview Deployment

1. Create a new branch: `git checkout -b test-preview`
2. Make a small change to code
3. Commit and push: `git push origin test-preview`
4. Create pull request on GitHub
5. Vercel automatically creates preview deployment
6. Preview URL appears in PR comments

## Preview Deployment URL Format

Preview URLs follow this pattern:

```
https://[project-name]-[branch-name]-[team-slug].vercel.app
```

### Example URLs

```
# Feature branch
https://ai-seo-agent-saas-frontend-feature-branch-myteam.vercel.app

# Bug fix branch
https://ai-seo-agent-saas-frontend-bugfix-issue-123-myteam.vercel.app

# Development branch
https://ai-seo-agent-saas-frontend-develop-myteam.vercel.app
```

## Preview Deployment Workflow

### Step 1: Create Feature Branch

```bash
# Create and checkout new branch
git checkout -b feature/new-feature

# Make changes to code
# ...

# Commit changes
git add .
git commit -m "Add new feature"
```

### Step 2: Push to GitHub

```bash
# Push branch to GitHub
git push origin feature/new-feature
```

### Step 3: Create Pull Request

1. Go to GitHub repository
2. Click "Compare & pull request"
3. Add PR title and description
4. Click "Create pull request"

### Step 4: Vercel Creates Preview

1. Vercel webhook receives PR event
2. Vercel starts building preview deployment
3. Build progress shown in PR checks
4. Preview URL added to PR comments

### Step 5: Test Preview Deployment

1. Click preview URL in PR comments
2. Test all features in preview environment
3. Verify environment variables are correct
4. Check performance metrics
5. Review build logs if needed

### Step 6: Review and Merge

1. Request code review from team members
2. Address review comments
3. Push additional commits if needed
4. Preview automatically updates with new commits
5. Merge PR when approved
6. Preview deployment automatically deleted

## GitHub PR Comments

Vercel automatically adds comments to pull requests with:

### Deployment Status Comment

```
✅ Preview deployment ready!

🔍 Inspect: https://vercel.com/...
✨ Preview: https://ai-seo-agent-saas-frontend-feature-branch-myteam.vercel.app
📊 Metrics: [View Web Vitals]
```

### Performance Metrics

```
Web Vitals:
- LCP: 2.5s (Good)
- FID: 50ms (Good)
- CLS: 0.1 (Good)
```

### Build Logs

```
Build Duration: 2m 15s
Deployment Size: 1.2 MB
```

## Environment Variables in Preview

Preview deployments use environment variables scoped to "Preview":

### Configure Preview Environment Variables

1. Go to Vercel Project Settings → Environment Variables
2. For each variable, set scope to "Preview"
3. Variables automatically applied to preview deployments

### Example Preview Variables

```bash
# API Configuration
VITE_API_URL=https://api-staging.yourdomain.com
VITE_ENVIRONMENT=preview

# Authentication
VITE_CLERK_PUBLISHABLE_KEY=pk_test_[your-test-key]

# Analytics
VITE_ANALYTICS_ENABLED=true
VITE_SENTRY_DSN=https://[your-sentry-key]@sentry.io/[project-id]

# Feature Flags
VITE_ENABLE_BETA_FEATURES=true
```

## Preview Deployment Settings

### Configure Preview Behavior

1. Go to Vercel Project Settings → Git
2. Configure:
   - **Deploy on Pull Request**: Enable/disable preview deployments
   - **Preview Branches**: Specify which branches get previews
   - **Automatic Cleanup**: Delete preview when PR closed
   - **Automatic Redeploy**: Redeploy on new commits

### Preview Branch Configuration

```
Deploy on Pull Request: ✓ Enabled
Preview Branches: develop, staging
Automatic Cleanup: ✓ Enabled
Automatic Redeploy: ✓ Enabled
```

## Testing Preview Deployments

### Functional Testing

1. Test all major features in preview
2. Verify forms and interactions work
3. Test API connectivity
4. Check error handling
5. Verify data persistence

### Performance Testing

1. Check Web Vitals in Vercel Analytics
2. Monitor page load times
3. Check bundle size
4. Verify images are optimized
5. Check for performance regressions

### Cross-Browser Testing

1. Test in Chrome, Firefox, Safari, Edge
2. Test on mobile devices
3. Test on different screen sizes
4. Verify responsive design
5. Check accessibility

### Environment Testing

1. Verify correct API endpoint is used
2. Check environment variables are loaded
3. Verify authentication works
4. Test with staging data
5. Verify analytics tracking

## Sharing Preview Deployments

### Share Preview URL

1. Copy preview URL from PR comments
2. Share with team members
3. Share with stakeholders
4. Share with clients

### Preview URL Expiration

- Preview deployments remain active while PR is open
- Automatically deleted when PR is closed
- Can be manually deleted in Vercel dashboard
- Typically available for 7 days after PR closure (configurable)

### Protect Preview Deployments

1. Go to Vercel Project Settings → Security
2. Enable "Password Protection" (optional)
3. Set password for preview deployments
4. Share password with authorized users

## Troubleshooting

### Issue: Preview deployment not created

**Solution**:
1. Verify "Deploy on Pull Request" is enabled
2. Check GitHub webhook is configured
3. Verify branch is not in exclusion list
4. Check Vercel build logs for errors
5. Try creating new PR

### Issue: Preview deployment stuck in building

**Solution**:
1. Check build logs for errors
2. Verify build command is correct
3. Check for infinite loops in build
4. Increase build timeout if needed
5. Cancel and retry deployment

### Issue: Preview deployment shows wrong content

**Solution**:
1. Verify correct branch is deployed
2. Check environment variables are correct
3. Clear browser cache
4. Hard refresh (Ctrl+Shift+R)
5. Check for caching issues

### Issue: Preview URL not accessible

**Solution**:
1. Verify deployment status is "Ready"
2. Check URL is correct
3. Verify no password protection
4. Check firewall/network settings
5. Try different browser

### Issue: Environment variables not loading in preview

**Solution**:
1. Verify variables are scoped to "Preview"
2. Check variable names are correct
3. Verify variables are not overridden
4. Redeploy preview deployment
5. Check deployment logs

### Issue: Preview deployment deleted too quickly

**Solution**:
1. Go to Vercel Project Settings → Git
2. Disable "Automatic Cleanup" (if needed)
3. Manually delete preview when ready
4. Or configure longer retention period

## Best Practices

### 1. Use Descriptive Branch Names

```bash
# Good branch names
feature/user-authentication
bugfix/ranking-calculation
improvement/performance-optimization

# Avoid generic names
feature/test
bugfix/fix
improvement/update
```

### 2. Write Clear PR Descriptions

```markdown
## Description
Brief description of changes

## Changes
- Change 1
- Change 2
- Change 3

## Testing
- [ ] Tested locally
- [ ] Tested in preview
- [ ] Cross-browser tested

## Screenshots
[Add screenshots if UI changes]
```

### 3. Test Thoroughly Before Merging

1. Test all features in preview
2. Check performance metrics
3. Verify no console errors
4. Test on multiple devices
5. Get code review approval

### 4. Monitor Preview Deployments

1. Check build logs for warnings
2. Monitor performance metrics
3. Watch for error spikes
4. Review analytics data
5. Track deployment trends

### 5. Clean Up Old Previews

1. Close merged PRs promptly
2. Delete abandoned branches
3. Monitor preview storage usage
4. Archive old preview data
5. Keep preview environment clean

## Advanced Configuration

### Custom Preview Domain

1. Go to Vercel Project Settings → Domains
2. Add preview domain (e.g., `preview.yourdomain.com`)
3. Configure DNS records
4. Preview deployments use custom domain

### Preview Deployment Retention

1. Go to Vercel Project Settings → Git
2. Configure preview retention period
3. Options: 7 days, 30 days, 90 days, never delete
4. Longer retention uses more storage

### Preview Deployment Limits

1. Go to Vercel Project Settings → Limits
2. Configure maximum concurrent previews
3. Configure maximum preview storage
4. Set up alerts for limit exceeded

### Preview Deployment Notifications

1. Go to Vercel Project Settings → Notifications
2. Enable preview deployment notifications
3. Configure notification channels (email, Slack, etc.)
4. Set notification triggers

## Integration with CI/CD

### GitHub Actions Integration

```yaml
name: Deploy Preview

on:
  pull_request:
    types: [opened, synchronize]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: vercel/action@master
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
```

### Slack Integration

1. Go to Vercel Project Settings → Integrations
2. Add Slack integration
3. Configure notification channels
4. Receive preview deployment notifications in Slack

## References

- [Vercel Preview Deployments](https://vercel.com/docs/concepts/deployments/preview-deployments)
- [GitHub Integration](https://vercel.com/docs/git/github)
- [Environment Variables](https://vercel.com/docs/concepts/projects/environment-variables)
- [Performance Monitoring](https://vercel.com/docs/concepts/analytics)

---

**Last Updated**: 2024
**Maintained By**: Development Team
