# Task 1.4: Setup Vercel Frontend Deployment - Complete Guide

## Overview

This guide provides step-by-step instructions for setting up Vercel frontend deployment for the AI SEO Agent SaaS Platform. Vercel is a modern deployment platform optimized for Next.js and React applications with built-in CI/CD, preview deployments, and analytics.

## Prerequisites

- GitHub account with repository access
- Vercel account (free tier available)
- Node.js 18+ installed locally
- npm or yarn package manager
- Git configured locally

## Step 1: Create Vercel Account and Project

### 1.1 Create Vercel Account

1. Visit https://vercel.com/signup
2. Sign up using GitHub account (recommended for seamless integration)
3. Authorize Vercel to access your GitHub account
4. Complete email verification if required

### 1.2 Create Vercel Project

1. Go to https://vercel.com/dashboard
2. Click "Add New..." → "Project"
3. Select your GitHub repository (ai-seo-agent-saas)
4. Click "Import"

**Configuration Options:**
- **Project Name**: ai-seo-agent-saas-frontend
- **Framework Preset**: React (or Next.js if using Next.js)
- **Root Directory**: ./ (or ./frontend if frontend is in subdirectory)
- **Build Command**: npm run build (or yarn build)
- **Output Directory**: dist (for Vite) or .next (for Next.js)
- **Install Command**: npm install (or yarn install)

### 1.3 Verify Project Creation

After import completes:
- Project appears in Vercel dashboard
- GitHub integration is active
- Initial deployment may have started
- Check deployment status in "Deployments" tab

## Step 2: Connect GitHub Repository

### 2.1 GitHub Integration Setup

The GitHub integration is automatically configured when you import the project. Verify:

1. Go to Project Settings → Git
2. Confirm:
   - **Production Branch**: main (or your default branch)
   - **Deploy on Push**: Enabled
   - **Deploy on Pull Request**: Enabled (for preview deployments)

### 2.2 Configure Branch Deployments

1. Go to Project Settings → Git
2. Under "Deploy on Push":
   - **Production Branch**: main
   - **Preview Branches**: develop, staging (optional)

### 2.3 GitHub Webhook Verification

Vercel automatically creates GitHub webhooks:

1. Go to GitHub repository → Settings → Webhooks
2. Verify Vercel webhook is present:
   - **Payload URL**: https://api.vercel.com/webhooks/github/...
   - **Events**: Push events, Pull request events
   - **Status**: Should show successful deliveries

## Step 3: Configure Environment Variables

### 3.1 Add Environment Variables in Vercel

1. Go to Project Settings → Environment Variables
2. Add the following variables:

**Development Environment:**
```
VITE_API_URL=http://localhost:8000
VITE_APP_NAME=AI SEO Agent (Dev)
VITE_ENVIRONMENT=development
```

**Preview Environment:**
```
VITE_API_URL=https://api-staging.yourdomain.com
VITE_APP_NAME=AI SEO Agent (Preview)
VITE_ENVIRONMENT=preview
```

**Production Environment:**
```
VITE_API_URL=https://api.yourdomain.com
VITE_APP_NAME=AI SEO Agent
VITE_ENVIRONMENT=production
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_YW11c2VkLXR1bmEtNDcuY2xlcmsuYWNjb3VudHMuZGV2
```

### 3.2 Environment Variable Scope

For each variable, set the scope:
- **Development**: Only for local development
- **Preview**: For preview deployments (pull requests)
- **Production**: For production deployments

### 3.3 Sensitive Variables

For sensitive variables (API keys, secrets):
1. Use Vercel's encrypted storage
2. Never commit to Git
3. Rotate keys regularly
4. Use different keys for each environment

**Example Sensitive Variables:**
```
CLERK_SECRET_KEY=sk_test_YW6spzhggu0844SumSBgI3ril3Y8Qs0UlgSWTuTTjg
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
```

## Step 4: Set Up Custom Domain

### 4.1 Add Custom Domain

1. Go to Project Settings → Domains
2. Click "Add Domain"
3. Enter your domain (e.g., app.yourdomain.com)
4. Choose domain configuration:
   - **Use Nameservers** (recommended): Update DNS nameservers to Vercel's
   - **Add DNS Record**: Add CNAME record to your DNS provider

### 4.2 Configure DNS (if using CNAME)

If using your existing DNS provider:

1. Go to your DNS provider (GoDaddy, Namecheap, Route53, etc.)
2. Add CNAME record:
   - **Name**: app (or subdomain)
   - **Type**: CNAME
   - **Value**: cname.vercel-dns.com
3. Wait for DNS propagation (5-30 minutes)

### 4.3 SSL Certificate

Vercel automatically provisions SSL certificates:
- Automatic HTTPS enabled
- Certificate auto-renewal
- No additional configuration needed

### 4.4 Verify Domain

1. Return to Vercel Domains settings
2. Wait for domain verification (usually 5-10 minutes)
3. Status should show "Valid Configuration"
4. Test HTTPS access: https://app.yourdomain.com

## Step 5: Configure Preview Deployments

### 5.1 Enable Preview Deployments

Preview deployments are enabled by default:
- Every pull request gets a unique preview URL
- Automatic deployment on PR creation
- Automatic cleanup on PR closure

### 5.2 Preview Deployment Settings

1. Go to Project Settings → Git
2. Configure:
   - **Deploy on Pull Request**: Enabled
   - **Preview Branches**: develop, staging (optional)
   - **Automatic Cleanup**: Enabled (recommended)

### 5.3 Preview URL Format

Preview URLs follow this pattern:
```
https://[project-name]-[branch-name]-[team-slug].vercel.app
```

Example:
```
https://ai-seo-agent-saas-frontend-feature-branch-myteam.vercel.app
```

### 5.4 Preview Deployment Comments

GitHub comments are automatically added to PRs:
- Preview URL link
- Deployment status
- Build logs link
- Performance metrics

## Step 6: Set Up Analytics and Monitoring

### 6.1 Enable Vercel Analytics

1. Go to Project Settings → Analytics
2. Click "Enable Web Analytics"
3. Vercel injects analytics script automatically

### 6.2 Configure Analytics

Analytics tracks:
- Page load times
- Core Web Vitals (LCP, FID, CLS)
- User interactions
- Error rates
- Traffic patterns

### 6.3 View Analytics Dashboard

1. Go to Project → Analytics tab
2. View metrics:
   - **Real User Monitoring (RUM)**: Actual user data
   - **Web Vitals**: Core Web Vitals performance
   - **Traffic**: Page views and unique visitors
   - **Errors**: JavaScript errors and exceptions

### 6.4 Set Up Monitoring Alerts

1. Go to Project Settings → Monitoring
2. Configure alerts for:
   - Build failures
   - Deployment errors
   - Performance degradation
   - Error rate spikes

## Step 7: Test Deployment Pipeline

### 7.1 Test Production Deployment

1. Make a commit to main branch
2. Push to GitHub
3. Vercel automatically triggers deployment
4. Monitor deployment in Vercel dashboard:
   - **Building**: Code is being built
   - **Ready**: Deployment successful
   - **Error**: Build or deployment failed

### 7.2 Test Preview Deployment

1. Create a new branch: `git checkout -b test-preview`
2. Make a small change to code
3. Push branch: `git push origin test-preview`
4. Create pull request on GitHub
5. Vercel automatically creates preview deployment
6. Preview URL appears in PR comments

### 7.3 Test Custom Domain

1. Visit https://app.yourdomain.com
2. Verify page loads correctly
3. Check HTTPS certificate is valid
4. Test all major features

### 7.4 Test Environment Variables

1. Create a test page that displays environment variables
2. Deploy to preview
3. Verify correct environment variables are loaded
4. Verify sensitive variables are not exposed

## Step 8: Document Vercel Configuration

### 8.1 Create Configuration Reference

Create `docs/VERCEL_CONFIGURATION_REFERENCE.md`:

```markdown
# Vercel Configuration Reference

## Project Settings
- **Project Name**: ai-seo-agent-saas-frontend
- **Framework**: React with Vite
- **Build Command**: npm run build
- **Output Directory**: dist
- **Install Command**: npm install

## Domains
- **Production Domain**: app.yourdomain.com
- **Preview Domain**: [branch-name].ai-seo-agent-saas-frontend.vercel.app

## Environment Variables
- Development: VITE_API_URL=http://localhost:8000
- Preview: VITE_API_URL=https://api-staging.yourdomain.com
- Production: VITE_API_URL=https://api.yourdomain.com

## Deployment Branches
- **Production**: main
- **Preview**: develop, staging

## Monitoring
- Analytics: Enabled
- Web Vitals: Enabled
- Error Tracking: Enabled
```

### 8.2 Create Deployment Checklist

Create `docs/VERCEL_DEPLOYMENT_CHECKLIST.md`:

```markdown
# Vercel Deployment Checklist

## Pre-Deployment
- [ ] All tests passing locally
- [ ] Code review completed
- [ ] Environment variables configured
- [ ] Build succeeds locally
- [ ] No console errors or warnings

## Deployment
- [ ] Push to GitHub
- [ ] Vercel deployment triggered
- [ ] Build completes successfully
- [ ] Deployment status shows "Ready"
- [ ] Preview URL accessible

## Post-Deployment
- [ ] Test all major features
- [ ] Verify environment variables loaded
- [ ] Check analytics dashboard
- [ ] Monitor error rates
- [ ] Verify custom domain working
- [ ] Check HTTPS certificate valid
```

### 8.3 Create Troubleshooting Guide

Create `docs/VERCEL_TROUBLESHOOTING_GUIDE.md`:

```markdown
# Vercel Troubleshooting Guide

## Build Failures

### Issue: "npm ERR! code ERESOLVE"
**Solution**: 
- Clear npm cache: npm cache clean --force
- Delete node_modules: rm -rf node_modules
- Reinstall: npm install
- Update package-lock.json

### Issue: "Module not found"
**Solution**:
- Check import paths are correct
- Verify file exists
- Check for typos in filenames
- Ensure all dependencies installed

## Deployment Issues

### Issue: "Deployment stuck in Building"
**Solution**:
- Check build logs for errors
- Verify build command is correct
- Check for infinite loops in build
- Increase build timeout if needed

### Issue: "Custom domain not working"
**Solution**:
- Verify DNS records are correct
- Wait for DNS propagation (up to 48 hours)
- Check domain is added in Vercel
- Verify SSL certificate is valid

## Performance Issues

### Issue: "Slow page load times"
**Solution**:
- Check Core Web Vitals in Analytics
- Optimize images and assets
- Enable caching headers
- Use CDN for static assets
- Minimize JavaScript bundle size

### Issue: "High error rates"
**Solution**:
- Check error logs in Analytics
- Review recent code changes
- Check API connectivity
- Verify environment variables
- Monitor server logs
```

## Verification Checklist

- [ ] Vercel account created
- [ ] Project imported from GitHub
- [ ] GitHub integration verified
- [ ] Environment variables configured for all environments
- [ ] Custom domain added and verified
- [ ] SSL certificate active
- [ ] Preview deployments enabled
- [ ] Analytics enabled
- [ ] Production deployment tested
- [ ] Preview deployment tested
- [ ] Custom domain tested
- [ ] Environment variables verified
- [ ] Documentation created
- [ ] Troubleshooting guide created

## Next Steps

1. **Task 1.5**: Create FastAPI Project Structure
2. **Task 1.6**: Implement Database Schema and Migrations
3. **Task 1.7**: Setup Authentication System
4. **Task 1.8**: Create Base API Endpoints

## Support and Resources

- **Vercel Documentation**: https://vercel.com/docs
- **Vercel CLI**: https://vercel.com/cli
- **GitHub Integration**: https://vercel.com/docs/git/github
- **Environment Variables**: https://vercel.com/docs/concepts/projects/environment-variables
- **Custom Domains**: https://vercel.com/docs/concepts/projects/domains/add-a-domain
- **Analytics**: https://vercel.com/docs/concepts/analytics

## Deployment Automation Script

See `scripts/vercel_deployment.sh` for automated deployment commands.

## Estimated Time

- Account creation: 5 minutes
- Project import: 5 minutes
- Environment configuration: 10 minutes
- Custom domain setup: 15 minutes
- Testing: 20 minutes
- **Total: ~55 minutes**

---

**Status**: ✅ Complete
**Last Updated**: 2024
**Maintained By**: Development Team
