# Vercel Troubleshooting Guide

This guide provides solutions for common issues encountered when using Vercel for frontend deployment.

## Build Failures

### Issue: "npm ERR! code ERESOLVE"

**Symptoms**:
- Build fails with ERESOLVE error
- Dependency conflict error
- npm install fails

**Root Cause**:
- Conflicting package versions
- Incompatible dependencies
- npm cache corruption

**Solutions**:

1. **Clear npm cache**:
```bash
npm cache clean --force
```

2. **Delete node_modules and reinstall**:
```bash
rm -rf node_modules package-lock.json
npm install
```

3. **Use legacy peer deps flag**:
```bash
npm install --legacy-peer-deps
```

4. **Update package.json**:
```bash
npm update
npm audit fix
```

5. **Use npm 7+ with --force**:
```bash
npm install --force
```

### Issue: "Module not found"

**Symptoms**:
- Build fails with "Cannot find module" error
- Import path error
- File not found error

**Root Cause**:
- Incorrect import path
- File doesn't exist
- Typo in filename
- Missing dependency

**Solutions**:

1. **Verify import path**:
```javascript
// Wrong
import Component from './components/Button'

// Correct
import Component from './components/Button.tsx'
```

2. **Check file exists**:
```bash
ls -la src/components/Button.tsx
```

3. **Verify dependency is installed**:
```bash
npm list react-router-dom
```

4. **Install missing dependency**:
```bash
npm install react-router-dom
```

5. **Check for typos**:
- Verify filename case matches import
- Check for extra spaces or special characters
- Verify file extension is correct

### Issue: "Unexpected token" or "Syntax error"

**Symptoms**:
- Build fails with syntax error
- Unexpected token error
- Parse error

**Root Cause**:
- Invalid JavaScript/TypeScript syntax
- Incorrect JSX syntax
- Missing semicolon or bracket
- Incompatible syntax for Node version

**Solutions**:

1. **Check syntax locally**:
```bash
npm run build
```

2. **Verify TypeScript configuration**:
```bash
cat tsconfig.json
```

3. **Check for JSX issues**:
```javascript
// Wrong
const Component = () => <div>Hello</div>

// Correct
const Component = () => {
  return <div>Hello</div>
}
```

4. **Update Node version**:
- Go to Vercel Project Settings → General
- Update Node.js version to 18+

5. **Check for unsupported syntax**:
- Avoid optional chaining in older Node versions
- Use babel for transpilation if needed

### Issue: "Build timeout"

**Symptoms**:
- Build takes longer than 45 minutes
- Build is killed by timeout
- "Build timeout exceeded" error

**Root Cause**:
- Large dependencies
- Slow network
- Infinite loop in build
- Too many files to process

**Solutions**:

1. **Optimize dependencies**:
```bash
npm audit
npm update
npm prune
```

2. **Remove unused dependencies**:
```bash
npm uninstall unused-package
```

3. **Check for infinite loops**:
- Review recent code changes
- Check build scripts for loops
- Verify no circular dependencies

4. **Increase build timeout** (if available):
- Contact Vercel support for timeout increase
- Optimize build process

5. **Use build cache**:
- Vercel automatically caches dependencies
- Ensure cache is not disabled

### Issue: "Out of memory" error

**Symptoms**:
- Build fails with "out of memory" error
- "FATAL ERROR: CALL_AND_RETRY_LAST" error
- Build process killed

**Root Cause**:
- Large bundle size
- Memory leak in build process
- Too many files to process
- Insufficient memory allocation

**Solutions**:

1. **Optimize bundle size**:
```bash
npm run build -- --analyze
```

2. **Remove large dependencies**:
- Identify large packages
- Find alternatives or remove if unused

3. **Split code**:
```javascript
// Use dynamic imports
const Component = lazy(() => import('./Component'))
```

4. **Increase Node memory** (in vercel.json):
```json
{
  "buildCommand": "NODE_OPTIONS=--max-old-space-size=4096 npm run build"
}
```

## Deployment Issues

### Issue: "Deployment stuck in Building"

**Symptoms**:
- Deployment shows "Building" status for hours
- Build doesn't complete
- No error message

**Root Cause**:
- Build process hanging
- Network issue
- Infinite loop in build
- Resource exhaustion

**Solutions**:

1. **Check build logs**:
- Go to Vercel dashboard
- Click on deployment
- Review build logs for errors

2. **Cancel and retry**:
- Click "Cancel" on deployment
- Make a new commit and push
- Trigger new deployment

3. **Check for infinite loops**:
- Review recent code changes
- Look for loops in build scripts
- Check for circular dependencies

4. **Increase build timeout**:
- Contact Vercel support
- Request timeout increase

5. **Simplify build process**:
- Remove unnecessary build steps
- Optimize build scripts

### Issue: "Deployment failed"

**Symptoms**:
- Deployment shows "Error" status
- Error message in deployment logs
- Deployment doesn't complete

**Root Cause**:
- Build error
- Deployment error
- Configuration error
- Resource error

**Solutions**:

1. **Check deployment logs**:
- Go to Vercel dashboard
- Click on failed deployment
- Review error message

2. **Fix build error**:
- Address error in code
- Commit and push fix
- Trigger new deployment

3. **Verify configuration**:
- Check build command
- Check output directory
- Check environment variables

4. **Check resource limits**:
- Verify deployment size < 250 MB
- Check function timeout
- Verify memory allocation

### Issue: "Custom domain not working"

**Symptoms**:
- Domain shows "Pending Verification"
- Domain shows "Invalid Configuration"
- Domain doesn't resolve
- HTTPS certificate error

**Root Cause**:
- DNS records not configured
- DNS propagation not complete
- Incorrect DNS records
- Certificate provisioning delay

**Solutions**:

1. **Verify DNS records**:
```bash
nslookup app.yourdomain.com
dig app.yourdomain.com CNAME
```

2. **Check DNS propagation**:
- Use https://www.whatsmydns.net/
- Wait for DNS propagation (up to 48 hours)

3. **Verify Vercel configuration**:
- Go to Project Settings → Domains
- Check domain status
- Verify DNS records match Vercel's requirements

4. **Clear DNS cache**:
```bash
# Windows
ipconfig /flushdns

# Mac
sudo dscacheutil -flushcache

# Linux
sudo systemctl restart systemd-resolved
```

5. **Try different DNS servers**:
- Use Google DNS: 8.8.8.8
- Use Cloudflare DNS: 1.1.1.1

### Issue: "HTTPS certificate error"

**Symptoms**:
- "Certificate not found" error
- "Certificate expired" error
- "Invalid certificate" error
- Browser shows certificate warning

**Root Cause**:
- Certificate not provisioned
- Certificate expired
- Domain not verified
- Certificate mismatch

**Solutions**:

1. **Wait for certificate provisioning**:
- Vercel provisions certificates automatically
- Wait up to 24 hours for provisioning

2. **Verify domain is correct**:
- Go to Project Settings → Domains
- Verify domain matches certificate

3. **Check certificate status**:
- Use https://crt.sh/
- Search for your domain
- Verify certificate is valid

4. **Force certificate renewal**:
- Remove domain from Vercel
- Re-add domain to Vercel
- Wait for new certificate

5. **Contact Vercel support**:
- If certificate issues persist
- Provide domain and error details

## Performance Issues

### Issue: "Slow page load times"

**Symptoms**:
- Page takes > 3 seconds to load
- LCP > 2.5 seconds
- FID > 100 milliseconds
- CLS > 0.1

**Root Cause**:
- Large bundle size
- Unoptimized images
- Slow API calls
- Inefficient code
- Poor caching

**Solutions**:

1. **Analyze bundle size**:
```bash
npm run build -- --analyze
```

2. **Optimize images**:
- Use next/image or similar
- Compress images
- Use WebP format
- Lazy load images

3. **Code splitting**:
```javascript
// Use dynamic imports
const Component = lazy(() => import('./Component'))
```

4. **Optimize API calls**:
- Reduce number of API calls
- Cache API responses
- Use pagination
- Optimize query parameters

5. **Enable caching**:
- Set cache headers
- Use CDN caching
- Cache static assets

### Issue: "High error rates"

**Symptoms**:
- Error rate > 5%
- Many JavaScript errors
- API errors
- 500 errors

**Root Cause**:
- Code bugs
- API issues
- Configuration error
- Resource exhaustion

**Solutions**:

1. **Check error logs**:
- Go to Project → Analytics
- Review error tracking
- Identify error patterns

2. **Review recent changes**:
- Check recent commits
- Identify problematic changes
- Revert if necessary

3. **Check API connectivity**:
- Verify API endpoint is correct
- Check API is responding
- Verify authentication

4. **Monitor resource usage**:
- Check memory usage
- Check CPU usage
- Check database connections

5. **Enable error tracking**:
- Set up Sentry integration
- Configure error alerts
- Monitor error trends

### Issue: "High memory usage"

**Symptoms**:
- Memory usage > 80%
- Application crashes
- "Out of memory" errors
- Slow performance

**Root Cause**:
- Memory leak
- Large data structures
- Inefficient code
- Too many concurrent requests

**Solutions**:

1. **Identify memory leak**:
- Use Chrome DevTools
- Monitor memory over time
- Identify growing memory

2. **Optimize data structures**:
- Use efficient data structures
- Avoid storing large objects
- Clean up unused data

3. **Implement pagination**:
- Load data in chunks
- Implement infinite scroll
- Reduce data in memory

4. **Monitor memory usage**:
- Set up monitoring alerts
- Track memory trends
- Identify patterns

## Environment Variable Issues

### Issue: "Environment variables not loading"

**Symptoms**:
- Application uses wrong API endpoint
- Environment variables are undefined
- Configuration not applied

**Root Cause**:
- Variables not configured in Vercel
- Wrong environment scope
- Variable name typo
- Deployment not redeployed

**Solutions**:

1. **Verify variables are configured**:
- Go to Project Settings → Environment Variables
- Verify all variables are listed
- Verify correct environment scope

2. **Check variable names**:
- Verify variable name matches code
- Check for typos
- Verify case sensitivity

3. **Redeploy after adding variables**:
- Add variables to Vercel
- Trigger new deployment
- Variables applied to new deployment

4. **Check deployment logs**:
- Go to deployment logs
- Search for environment variable loading
- Verify variables are loaded

5. **Test locally**:
- Create .env.local file
- Add variables
- Test locally before deploying

### Issue: "Sensitive variables exposed"

**Symptoms**:
- API keys visible in logs
- Secrets exposed in code
- Credentials in error messages

**Root Cause**:
- Secrets committed to Git
- Secrets logged
- Secrets in error messages
- Secrets in client-side code

**Solutions**:

1. **Never commit secrets**:
- Add .env.local to .gitignore
- Use Vercel's encrypted storage
- Rotate exposed secrets immediately

2. **Don't log secrets**:
- Remove secrets from logs
- Use secret masking
- Sanitize error messages

3. **Use server-side only**:
- Keep secrets on server
- Don't expose to client
- Use API endpoints for sensitive operations

4. **Rotate compromised secrets**:
- Generate new API keys
- Update in Vercel
- Revoke old keys

## GitHub Integration Issues

### Issue: "Webhook not working"

**Symptoms**:
- Deployments not triggered on push
- Pull request previews not created
- Webhook shows failed deliveries

**Root Cause**:
- Webhook not configured
- Webhook URL incorrect
- GitHub permissions issue
- Network issue

**Solutions**:

1. **Verify webhook is configured**:
- Go to GitHub Settings → Webhooks
- Verify Vercel webhook is present
- Check webhook URL

2. **Check webhook deliveries**:
- Go to webhook settings
- Click "Recent Deliveries"
- Review delivery status
- Check response codes

3. **Reconnect GitHub integration**:
- Go to Vercel Project Settings → Git
- Disconnect GitHub
- Reconnect GitHub
- Authorize permissions

4. **Check GitHub permissions**:
- Verify Vercel has access to repository
- Verify Vercel can read/write
- Check organization permissions

### Issue: "Deploy on push not working"

**Symptoms**:
- Push to main doesn't trigger deployment
- Deployment not created
- No deployment logs

**Root Cause**:
- Deploy on push disabled
- Webhook not working
- Branch not configured
- GitHub permissions issue

**Solutions**:

1. **Verify deploy on push is enabled**:
- Go to Project Settings → Git
- Verify "Deploy on Push" is enabled
- Verify production branch is correct

2. **Check webhook**:
- Go to GitHub Settings → Webhooks
- Verify Vercel webhook is present
- Check recent deliveries

3. **Verify branch**:
- Confirm pushing to correct branch
- Verify branch name matches configuration
- Check for branch protection rules

4. **Reconnect GitHub**:
- Disconnect and reconnect GitHub
- Re-authorize permissions
- Trigger new deployment

## Monitoring and Alerting Issues

### Issue: "Analytics not showing data"

**Symptoms**:
- Analytics dashboard is empty
- No Web Vitals data
- No traffic data
- No error data

**Root Cause**:
- Analytics not enabled
- Analytics script not loaded
- No traffic to application
- Data collection delay

**Solutions**:

1. **Verify analytics is enabled**:
- Go to Project Settings → Analytics
- Verify "Enable Web Analytics" is checked
- Verify analytics script is injected

2. **Check for traffic**:
- Visit application
- Generate some traffic
- Wait for data collection (up to 5 minutes)

3. **Check browser console**:
- Open browser DevTools
- Check for analytics errors
- Verify analytics script is loaded

4. **Wait for data collection**:
- Analytics data takes time to collect
- Wait 5-10 minutes for initial data
- Check again after waiting

### Issue: "Alerts not working"

**Symptoms**:
- Alerts not sent
- No notifications received
- Alert configuration not applied

**Root Cause**:
- Alerts not configured
- Alert threshold not met
- Notification channel not configured
- Alert disabled

**Solutions**:

1. **Verify alerts are configured**:
- Go to Project Settings → Monitoring
- Verify alerts are configured
- Check alert thresholds

2. **Verify notification channel**:
- Check email address is correct
- Verify Slack channel is configured
- Check notification settings

3. **Test alert**:
- Trigger alert condition
- Verify notification is sent
- Check notification channel

4. **Check alert logs**:
- Go to Project → Monitoring
- Review alert history
- Check for alert triggers

## General Troubleshooting Steps

### Step 1: Check Vercel Status

- Visit https://www.vercelstatus.com/
- Check for ongoing incidents
- Check for maintenance windows

### Step 2: Review Deployment Logs

1. Go to Vercel dashboard
2. Click on deployment
3. Review build logs
4. Look for error messages
5. Search for specific errors

### Step 3: Check Recent Changes

1. Review recent commits
2. Identify problematic changes
3. Check for configuration changes
4. Verify environment variables

### Step 4: Test Locally

1. Clone repository
2. Install dependencies
3. Run build locally
4. Test application locally
5. Verify configuration

### Step 5: Clear Cache

1. Clear browser cache
2. Clear Vercel cache
3. Clear npm cache
4. Clear DNS cache

### Step 6: Contact Support

If issue persists:
1. Gather error logs
2. Document steps to reproduce
3. Contact Vercel support
4. Provide project details

## Support Resources

- **Vercel Documentation**: https://vercel.com/docs
- **Vercel Community**: https://vercel.com/community
- **Vercel Status**: https://www.vercelstatus.com/
- **GitHub Issues**: https://github.com/vercel/vercel/issues
- **Stack Overflow**: https://stackoverflow.com/questions/tagged/vercel

## Common Error Codes

| Code | Meaning | Solution |
|------|---------|----------|
| **ERESOLVE** | Dependency conflict | Clear cache, reinstall |
| **ENOENT** | File not found | Check file path, verify file exists |
| **EACCES** | Permission denied | Check file permissions |
| **ETIMEDOUT** | Request timeout | Check network, increase timeout |
| **ECONNREFUSED** | Connection refused | Check API endpoint, verify service running |

---

**Last Updated**: 2024
**Maintained By**: Development Team
**Version**: 1.0
