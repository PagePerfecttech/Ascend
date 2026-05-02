# Vercel Custom Domain Configuration Guide

This guide provides detailed instructions for setting up and configuring custom domains in Vercel.

## Overview

Vercel supports multiple domain configuration methods:
1. **Nameservers** (Recommended): Transfer DNS to Vercel
2. **CNAME Records**: Add CNAME record to existing DNS provider
3. **A Records**: Direct IP address configuration

## Prerequisites

- Vercel project created and deployed
- Domain registered (GoDaddy, Namecheap, Route53, etc.)
- Access to domain registrar or DNS provider
- Admin access to Vercel project

## Method 1: Using Vercel Nameservers (Recommended)

This method is recommended as it provides the best integration and automatic SSL certificate management.

### Step 1: Add Domain in Vercel

1. Go to Vercel Dashboard → Your Project
2. Click "Settings" → "Domains"
3. Click "Add Domain"
4. Enter your domain (e.g., `app.yourdomain.com`)
5. Click "Add"

### Step 2: Update Nameservers at Registrar

Vercel will display nameservers to use:

```
ns1.vercel-dns.com
ns2.vercel-dns.com
ns3.vercel-dns.com
ns4.vercel-dns.com
```

Update nameservers at your domain registrar:

**GoDaddy**:
1. Go to GoDaddy.com → My Products
2. Click "Manage" next to your domain
3. Go to "Nameservers"
4. Click "Change Nameservers"
5. Select "Custom Nameservers"
6. Enter Vercel nameservers
7. Click "Save"

**Namecheap**:
1. Go to Namecheap.com → Dashboard
2. Click "Manage" next to your domain
3. Go to "Nameservers"
4. Select "Custom DNS"
5. Enter Vercel nameservers
6. Click "Save"

**Route53 (AWS)**:
1. Go to AWS Route53 → Hosted Zones
2. Select your domain
3. Note the nameservers
4. Update domain registrar with these nameservers
5. Or create NS records pointing to Vercel nameservers

**Other Registrars**:
- Look for "Nameservers" or "DNS Settings"
- Replace existing nameservers with Vercel nameservers
- Save changes

### Step 3: Wait for DNS Propagation

DNS propagation typically takes 5-30 minutes but can take up to 48 hours.

Check propagation status:
```bash
# Using nslookup
nslookup app.yourdomain.com

# Using dig
dig app.yourdomain.com

# Using host
host app.yourdomain.com
```

### Step 4: Verify Domain in Vercel

1. Return to Vercel Domains settings
2. Wait for status to show "Valid Configuration"
3. Domain is now active

## Method 2: Using CNAME Records

This method is useful if you want to keep your DNS provider but point a subdomain to Vercel.

### Step 1: Add Domain in Vercel

1. Go to Vercel Dashboard → Your Project
2. Click "Settings" → "Domains"
3. Click "Add Domain"
4. Enter your domain (e.g., `app.yourdomain.com`)
5. Click "Add"

### Step 2: Get CNAME Value

Vercel will display the CNAME value:
```
cname.vercel-dns.com
```

### Step 3: Add CNAME Record at DNS Provider

**GoDaddy**:
1. Go to GoDaddy.com → My Products
2. Click "Manage" next to your domain
3. Go to "DNS"
4. Click "Add" under "Records"
5. Select "CNAME" as record type
6. Enter:
   - **Name**: app (or your subdomain)
   - **Value**: cname.vercel-dns.com
7. Click "Save"

**Namecheap**:
1. Go to Namecheap.com → Dashboard
2. Click "Manage" next to your domain
3. Go to "Advanced DNS"
4. Click "Add New Record"
5. Select "CNAME Record"
6. Enter:
   - **Host**: app (or your subdomain)
   - **Value**: cname.vercel-dns.com
   - **TTL**: 30 min (or default)
7. Click "Save"

**Route53 (AWS)**:
1. Go to AWS Route53 → Hosted Zones
2. Select your domain
3. Click "Create Record"
4. Enter:
   - **Record Name**: app.yourdomain.com
   - **Record Type**: CNAME
   - **Value**: cname.vercel-dns.com
   - **TTL**: 300 (or default)
5. Click "Create Records"

**Other DNS Providers**:
- Look for "DNS Records" or "DNS Management"
- Add CNAME record with:
  - **Name/Host**: app (or your subdomain)
  - **Type**: CNAME
  - **Value**: cname.vercel-dns.com
- Save changes

### Step 4: Wait for DNS Propagation

DNS propagation typically takes 5-30 minutes.

### Step 5: Verify Domain in Vercel

1. Return to Vercel Domains settings
2. Wait for status to show "Valid Configuration"
3. Domain is now active

## Method 3: Using A Records

This method is useful for root domains (without subdomain).

### Step 1: Get Vercel IP Address

Vercel's IP address for A records:
```
76.76.19.0
```

### Step 2: Add A Record at DNS Provider

**GoDaddy**:
1. Go to GoDaddy.com → My Products
2. Click "Manage" next to your domain
3. Go to "DNS"
4. Click "Add" under "Records"
5. Select "A" as record type
6. Enter:
   - **Name**: @ (for root domain)
   - **Value**: 76.76.19.0
7. Click "Save"

**Namecheap**:
1. Go to Namecheap.com → Dashboard
2. Click "Manage" next to your domain
3. Go to "Advanced DNS"
4. Click "Add New Record"
5. Select "A Record"
6. Enter:
   - **Host**: @ (for root domain)
   - **Value**: 76.76.19.0
   - **TTL**: 30 min (or default)
7. Click "Save"

**Route53 (AWS)**:
1. Go to AWS Route53 → Hosted Zones
2. Select your domain
3. Click "Create Record"
4. Enter:
   - **Record Name**: yourdomain.com (root domain)
   - **Record Type**: A
   - **Value**: 76.76.19.0
   - **TTL**: 300 (or default)
5. Click "Create Records"

### Step 3: Wait for DNS Propagation

DNS propagation typically takes 5-30 minutes.

### Step 4: Verify Domain in Vercel

1. Return to Vercel Domains settings
2. Wait for status to show "Valid Configuration"
3. Domain is now active

## SSL Certificate Configuration

Vercel automatically provisions SSL certificates for all domains:

### Automatic SSL Certificate

- **Automatic HTTPS**: Enabled by default
- **Certificate Provider**: Let's Encrypt
- **Auto-Renewal**: Automatic (30 days before expiration)
- **No Configuration Needed**: Vercel handles everything

### Verify SSL Certificate

1. Visit your domain: `https://app.yourdomain.com`
2. Check certificate in browser:
   - Click lock icon in address bar
   - View certificate details
   - Verify domain matches
   - Verify certificate is valid

### Custom SSL Certificate

If you want to use your own SSL certificate:

1. Go to Vercel Project Settings → Domains
2. Click on your domain
3. Scroll to "SSL/TLS"
4. Click "Upload Custom Certificate"
5. Upload certificate and private key
6. Click "Save"

## Subdomain Configuration

### Add Subdomain

1. Go to Vercel Project Settings → Domains
2. Click "Add Domain"
3. Enter subdomain (e.g., `app.yourdomain.com`)
4. Configure DNS as described above

### Root Domain + Subdomain

To use both root domain and subdomain:

1. Add root domain: `yourdomain.com`
2. Add subdomain: `app.yourdomain.com`
3. Configure DNS for both
4. In Vercel, set one as production domain

### Wildcard Subdomain

To use wildcard subdomain (e.g., `*.yourdomain.com`):

1. Add domain: `*.yourdomain.com`
2. Configure DNS with wildcard CNAME:
   - **Name**: *
   - **Value**: cname.vercel-dns.com
3. All subdomains will point to Vercel

## Domain Verification

### Check Domain Status

```bash
# Check DNS propagation
nslookup app.yourdomain.com

# Check CNAME record
dig app.yourdomain.com CNAME

# Check A record
dig app.yourdomain.com A

# Check nameservers
dig app.yourdomain.com NS
```

### Verify in Vercel

1. Go to Vercel Project Settings → Domains
2. Check domain status:
   - **Valid Configuration**: Domain is correctly configured
   - **Pending Verification**: Waiting for DNS propagation
   - **Invalid Configuration**: DNS records are incorrect

### Test HTTPS

```bash
# Test HTTPS connection
curl -I https://app.yourdomain.com

# Check certificate
openssl s_client -connect app.yourdomain.com:443
```

## Troubleshooting

### Issue: Domain shows "Pending Verification"

**Solution**:
1. Verify DNS records are correctly configured
2. Wait for DNS propagation (up to 48 hours)
3. Check DNS propagation status: https://www.whatsmydns.net/
4. Clear DNS cache: `ipconfig /flushdns` (Windows) or `sudo dscacheutil -flushcache` (Mac)
5. Try different DNS servers: 8.8.8.8, 1.1.1.1

### Issue: Domain shows "Invalid Configuration"

**Solution**:
1. Verify CNAME or A record is correctly configured
2. Check for typos in DNS records
3. Verify record value matches Vercel's requirement
4. Wait for DNS propagation
5. Try removing and re-adding domain in Vercel

### Issue: HTTPS certificate not working

**Solution**:
1. Verify domain is correctly configured
2. Wait for certificate provisioning (up to 24 hours)
3. Clear browser cache
4. Try different browser
5. Check certificate status: https://crt.sh/

### Issue: Domain redirects to wrong site

**Solution**:
1. Verify DNS records point to Vercel
2. Check for conflicting DNS records
3. Verify domain is added in Vercel project
4. Check Vercel project settings for domain configuration
5. Clear DNS cache

### Issue: Subdomain not working

**Solution**:
1. Verify subdomain is added in Vercel
2. Check DNS records for subdomain
3. Verify CNAME or A record is correct
4. Wait for DNS propagation
5. Check for wildcard DNS records that might conflict

## Best Practices

1. **Use Vercel Nameservers** (Method 1)
   - Simplest setup
   - Best integration with Vercel
   - Automatic SSL certificate management

2. **Use CNAME for Subdomains** (Method 2)
   - Good for keeping existing DNS provider
   - Works well for subdomains
   - Requires manual DNS record management

3. **Use A Records for Root Domain** (Method 3)
   - Only option for root domain with some providers
   - Less flexible than CNAME
   - Requires manual DNS record management

4. **Monitor DNS Changes**
   - Keep track of DNS changes
   - Document DNS configuration
   - Test after making changes

5. **Use TTL Wisely**
   - Lower TTL (300-600) for frequent changes
   - Higher TTL (3600+) for stable configuration
   - Default TTL usually works fine

## References

- [Vercel Custom Domains Documentation](https://vercel.com/docs/concepts/projects/domains/add-a-domain)
- [Vercel Nameservers](https://vercel.com/docs/concepts/projects/domains/nameservers)
- [SSL/TLS Certificates](https://vercel.com/docs/concepts/projects/domains/ssl-tls)
- [DNS Propagation Checker](https://www.whatsmydns.net/)
- [Certificate Status](https://crt.sh/)

---

**Last Updated**: 2024
**Maintained By**: Development Team
