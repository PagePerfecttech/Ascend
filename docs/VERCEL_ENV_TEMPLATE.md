# Vercel Environment Variables Template

This document provides templates for configuring environment variables in Vercel for different environments.

## Overview

Environment variables in Vercel are scoped to specific environments:
- **Development**: Local development environment
- **Preview**: Pull request preview deployments
- **Production**: Production deployments

## Development Environment Variables

These variables are used for local development and should NOT be committed to Git.

```bash
# API Configuration
VITE_API_URL=http://localhost:8000
VITE_API_TIMEOUT=30000

# Application Configuration
VITE_APP_NAME=AI SEO Agent (Dev)
VITE_ENVIRONMENT=development
VITE_LOG_LEVEL=debug

# Authentication (Clerk)
VITE_CLERK_PUBLISHABLE_KEY=pk_test_[your-test-key]

# Analytics
VITE_ANALYTICS_ENABLED=false
VITE_SENTRY_DSN=

# Feature Flags
VITE_ENABLE_BETA_FEATURES=true
VITE_ENABLE_ANALYTICS=false
VITE_ENABLE_ERROR_TRACKING=false
```

## Preview Environment Variables

These variables are used for pull request preview deployments.

```bash
# API Configuration
VITE_API_URL=https://api-staging.yourdomain.com
VITE_API_TIMEOUT=30000

# Application Configuration
VITE_APP_NAME=AI SEO Agent (Preview)
VITE_ENVIRONMENT=preview
VITE_LOG_LEVEL=info

# Authentication (Clerk)
VITE_CLERK_PUBLISHABLE_KEY=pk_test_[your-test-key]

# Analytics
VITE_ANALYTICS_ENABLED=true
VITE_SENTRY_DSN=https://[your-sentry-key]@sentry.io/[project-id]

# Feature Flags
VITE_ENABLE_BETA_FEATURES=true
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_ERROR_TRACKING=true
```

## Production Environment Variables

These variables are used for production deployments.

```bash
# API Configuration
VITE_API_URL=https://api.yourdomain.com
VITE_API_TIMEOUT=30000

# Application Configuration
VITE_APP_NAME=AI SEO Agent
VITE_ENVIRONMENT=production
VITE_LOG_LEVEL=warn

# Authentication (Clerk)
VITE_CLERK_PUBLISHABLE_KEY=pk_live_[your-live-key]

# Analytics
VITE_ANALYTICS_ENABLED=true
VITE_SENTRY_DSN=https://[your-sentry-key]@sentry.io/[project-id]

# Feature Flags
VITE_ENABLE_BETA_FEATURES=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_ERROR_TRACKING=true
```

## Sensitive Variables (Secrets)

These variables contain sensitive information and should be stored securely in Vercel's encrypted storage.

### Development Secrets

```bash
# Database (if needed for local development)
DATABASE_URL=postgresql://user:password@localhost:5432/ai_seo_dev

# Redis (if needed for local development)
REDIS_URL=redis://localhost:6379

# API Keys
GOOGLE_SEARCH_CONSOLE_API_KEY=
GOOGLE_ANALYTICS_API_KEY=
GOOGLE_ADS_API_KEY=
SEMRUSH_API_KEY=
AHREFS_API_KEY=
MOZ_API_KEY=
```

### Preview Secrets

```bash
# Clerk Secret Key
CLERK_SECRET_KEY=sk_test_[your-test-secret-key]

# Database (staging)
DATABASE_URL=postgresql://user:password@staging-db.yourdomain.com:5432/ai_seo_staging

# Redis (staging)
REDIS_URL=redis://staging-redis.yourdomain.com:6379

# API Keys (staging/test accounts)
GOOGLE_SEARCH_CONSOLE_API_KEY=[staging-key]
GOOGLE_ANALYTICS_API_KEY=[staging-key]
GOOGLE_ADS_API_KEY=[staging-key]
SEMRUSH_API_KEY=[staging-key]
AHREFS_API_KEY=[staging-key]
MOZ_API_KEY=[staging-key]
```

### Production Secrets

```bash
# Clerk Secret Key
CLERK_SECRET_KEY=sk_live_[your-live-secret-key]

# Database (production)
DATABASE_URL=postgresql://user:password@prod-db.yourdomain.com:5432/ai_seo_prod

# Redis (production)
REDIS_URL=redis://prod-redis.yourdomain.com:6379

# API Keys (production accounts)
GOOGLE_SEARCH_CONSOLE_API_KEY=[production-key]
GOOGLE_ANALYTICS_API_KEY=[production-key]
GOOGLE_ADS_API_KEY=[production-key]
SEMRUSH_API_KEY=[production-key]
AHREFS_API_KEY=[production-key]
MOZ_API_KEY=[production-key]

# Stripe (if using for payments)
STRIPE_PUBLIC_KEY=pk_live_[your-live-key]
STRIPE_SECRET_KEY=sk_live_[your-live-key]
```

## How to Add Environment Variables in Vercel

### Via Vercel Dashboard

1. Go to your project in Vercel dashboard
2. Click "Settings" → "Environment Variables"
3. Click "Add New"
4. Enter variable name and value
5. Select environment scope (Development, Preview, Production)
6. Click "Save"

### Via Vercel CLI

```bash
# Install Vercel CLI
npm i -g vercel

# Link to your project
vercel link

# Add environment variable
vercel env add VITE_API_URL

# List all environment variables
vercel env ls

# Remove environment variable
vercel env rm VITE_API_URL
```

### Via .env.local (Local Development Only)

Create `.env.local` in your project root:

```bash
VITE_API_URL=http://localhost:8000
VITE_APP_NAME=AI SEO Agent (Dev)
VITE_ENVIRONMENT=development
VITE_CLERK_PUBLISHABLE_KEY=pk_test_[your-test-key]
```

**Important**: Never commit `.env.local` to Git. Add it to `.gitignore`:

```bash
# .gitignore
.env.local
.env.*.local
```

## Environment Variable Naming Conventions

- **Public variables** (accessible in browser): Prefix with `VITE_` (for Vite) or `NEXT_PUBLIC_` (for Next.js)
- **Private variables** (server-side only): No prefix
- **Use UPPERCASE_WITH_UNDERSCORES** for all variable names
- **Group related variables** with common prefixes (e.g., `VITE_API_*`, `VITE_CLERK_*`)

## Security Best Practices

1. **Never commit secrets to Git**
   - Use `.gitignore` to exclude `.env.local` and `.env.*.local`
   - Use Vercel's encrypted storage for production secrets

2. **Rotate secrets regularly**
   - Change API keys every 90 days
   - Immediately rotate compromised keys
   - Use different keys for each environment

3. **Use least privilege**
   - Only grant necessary permissions to API keys
   - Use read-only keys where possible
   - Restrict API key usage by IP or domain

4. **Audit access**
   - Review who has access to environment variables
   - Monitor API key usage
   - Set up alerts for suspicious activity

5. **Use different keys per environment**
   - Development: Test/sandbox keys
   - Preview: Test/staging keys
   - Production: Live/production keys

## Verification

To verify environment variables are correctly configured:

1. **In Vercel Dashboard**:
   - Go to Settings → Environment Variables
   - Verify all variables are listed
   - Verify correct environment scope

2. **In Deployment**:
   - Check deployment logs for environment variable loading
   - Verify application uses correct API endpoints
   - Test functionality with correct environment

3. **In Application**:
   - Add debug logging to verify variables are loaded
   - Check browser console for public variables
   - Verify API calls go to correct endpoint

## Troubleshooting

### Issue: Environment variables not loading

**Solution**:
1. Verify variables are added in Vercel dashboard
2. Check environment scope is correct
3. Redeploy after adding variables
4. Clear browser cache
5. Check deployment logs for errors

### Issue: API calls going to wrong endpoint

**Solution**:
1. Verify `VITE_API_URL` is set correctly
2. Check application code uses correct variable
3. Verify variable is prefixed with `VITE_` (for Vite)
4. Check for typos in variable name

### Issue: Secrets exposed in logs

**Solution**:
1. Never log sensitive variables
2. Use Vercel's built-in secret masking
3. Review deployment logs for exposed secrets
4. Rotate compromised secrets immediately

## References

- [Vercel Environment Variables Documentation](https://vercel.com/docs/concepts/projects/environment-variables)
- [Vite Environment Variables](https://vitejs.dev/guide/env-and-mode.html)
- [Clerk Environment Variables](https://clerk.com/docs/deployments/clerk-environment-variables)
- [Security Best Practices](https://owasp.org/www-project-top-ten/)

---

**Last Updated**: 2024
**Maintained By**: Development Team
