# Frontend Setup Guide
## AI SEO Agent SaaS Platform

---

## Overview

You want to set up:
1. **shadcn/ui** - Component library
2. **Magic** - Authentication
3. **Framer Motion** - Animations
4. **Motion Dev MCP** - MCP for motion
5. **Clerk** - Alternative authentication
6. **Mailtrap MCP** - Email service MCP

Let me provide a complete setup guide.

---

## Prerequisites

Before starting, ensure you have:

```bash
# Node.js 18+
node --version

# npm 9+
npm --version

# Git
git --version
```

---

## Step 1: Create React Project

### Option A: Vite (Recommended - Faster)

```bash
npm create vite@latest ai-seo-frontend -- --template react
cd ai-seo-frontend
npm install
```

### Option B: Create React App

```bash
npx create-react-app ai-seo-frontend
cd ai-seo-frontend
```

### Option C: Next.js (Recommended for Full-Stack)

```bash
npx create-next-app@latest ai-seo-frontend
cd ai-seo-frontend
```

---

## Step 2: Install shadcn/ui

### Initialize shadcn/ui

```bash
# For Vite + React
npx shadcn-ui@latest init

# For Next.js
npx shadcn-ui@latest init

# For Create React App
npx shadcn-ui@latest init
```

**During initialization, choose:**
- Style: New York (or your preference)
- Base color: Slate
- CSS variables: Yes
- TypeScript: Yes

### Add shadcn Components

```bash
# Add commonly used components
npx shadcn-ui@latest add button
npx shadcn-ui@latest add card
npx shadcn-ui@latest add input
npx shadcn-ui@latest add form
npx shadcn-ui@latest add dialog
npx shadcn-ui@latest add dropdown-menu
npx shadcn-ui@latest add table
npx shadcn-ui@latest add tabs
npx shadcn-ui@latest add alert
npx shadcn-ui@latest add badge
npx shadcn-ui@latest add chart
npx shadcn-ui@latest add select
npx shadcn-ui@latest add textarea
npx shadcn-ui@latest add toast
npx shadcn-ui@latest add tooltip
```

---

## Step 3: Install Framer Motion

```bash
npm install framer-motion
```

### Example Usage

```typescript
// components/AnimatedCard.tsx
import { motion } from 'framer-motion';

export function AnimatedCard() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="p-6 bg-white rounded-lg shadow-lg"
    >
      <h2>Animated Content</h2>
    </motion.div>
  );
}
```

---

## Step 4: Install Magic Authentication

### Install Magic SDK

```bash
npm install magic-sdk
```

### Setup Magic

```typescript
// lib/magic.ts
import { Magic } from 'magic-sdk';

const magic = new Magic(process.env.REACT_APP_MAGIC_API_KEY || '');

export default magic;
```

### Create Magic Login Component

```typescript
// components/MagicLogin.tsx
import { useState } from 'react';
import magic from '@/lib/magic';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';

export function MagicLogin() {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    setLoading(true);
    try {
      await magic.auth.loginWithMagicLink({ email });
      // Redirect to dashboard
      window.location.href = '/dashboard';
    } catch (error) {
      console.error('Login failed:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <Input
        type="email"
        placeholder="Enter your email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
      />
      <Button onClick={handleLogin} disabled={loading}>
        {loading ? 'Sending link...' : 'Send Magic Link'}
      </Button>
    </div>
  );
}
```

### Environment Variables

```bash
# .env.local
REACT_APP_MAGIC_API_KEY="ba301aad6182f9aa174e28f9230db849d4bce037a3ff0fc706b753b324e77c17"
```

---

## Step 5: Install Clerk Authentication (Alternative)

### Install Clerk

```bash
npm install @clerk/clerk-react
```

### Setup Clerk

```typescript
// main.tsx or App.tsx
import { ClerkProvider } from '@clerk/clerk-react';

const clerkPubKey = import.meta.env.VITE_CLERK_PUBLISHABLE_KEY;

function App() {
  return (
    <ClerkProvider publishableKey={clerkPubKey}>
      {/* Your app */}
    </ClerkProvider>
  );
}
```

### Create Clerk Login Component

```typescript
// components/ClerkLogin.tsx
import { SignIn } from '@clerk/clerk-react';

export function ClerkLogin() {
  return <SignIn />;
}
```

### Environment Variables

```bash
# .env.local
VITE_CLERK_PUBLISHABLE_KEY="your-clerk-key"
```

---

## Step 6: Install Motion Dev MCP

### Clone Repository

```bash
git clone https://github.com/Abhishekrajpurohit/motion-dev-mcp.git
cd motion-dev-mcp
npm install
npm run build
```

### Configure in Your Project

```json
{
  "mcpServers": {
    "motion-dev": {
      "command": "node",
      "args": ["path/to/motion-dev-mcp/dist/index.js"],
      "env": {},
      "disabled": false,
      "autoApprove": ["get_motion_components"]
    }
  }
}
```

---

## Step 7: Install Mailtrap MCP

### Clone Repository

```bash
git clone https://github.com/mailtrap/mailtrap-mcp.git
cd mailtrap-mcp
npm install
npm run build
```

### Configure in Your Project

```json
{
  "mcpServers": {
    "mailtrap": {
      "command": "node",
      "args": ["path/to/mailtrap-mcp/dist/index.js"],
      "env": {
        "MAILTRAP_API_TOKEN": "${MAILTRAP_API_TOKEN}"
      },
      "disabled": false,
      "autoApprove": ["send_email"]
    }
  }
}
```

### Environment Variables

```bash
# .env.local
MAILTRAP_API_TOKEN="your-mailtrap-token"
```

---

## Step 8: Install Magic MCP

### Install Magic MCP

```bash
npx -y @21st-dev/magic@latest
```

This installs the Magic MCP server for AI integration.

### Configure in Your Project

```json
{
  "mcpServers": {
    "magic": {
      "command": "node",
      "args": ["path/to/magic-mcp/dist/index.js"],
      "env": {
        "MAGIC_API_KEY": "${MAGIC_API_KEY}"
      },
      "disabled": false,
      "autoApprove": ["authenticate_user"]
    }
  }
}
```

---

## Step 9: Add Clerk Skills

### Install Clerk Skills

```bash
npx skills add clerk/skills
```

This adds Clerk authentication skills to your project.

---

## Complete Setup Script

Create a setup script to automate everything:

```bash
#!/bin/bash
# setup-frontend.sh

echo "🚀 Setting up AI SEO Frontend..."

# Step 1: Create React project
echo "📦 Creating React project..."
npm create vite@latest ai-seo-frontend -- --template react
cd ai-seo-frontend

# Step 2: Install dependencies
echo "📥 Installing dependencies..."
npm install

# Step 3: Initialize shadcn/ui
echo "🎨 Setting up shadcn/ui..."
npx shadcn-ui@latest init -y

# Step 4: Add shadcn components
echo "📦 Adding shadcn components..."
npx shadcn-ui@latest add button -y
npx shadcn-ui@latest add card -y
npx shadcn-ui@latest add input -y
npx shadcn-ui@latest add form -y
npx shadcn-ui@latest add dialog -y
npx shadcn-ui@latest add dropdown-menu -y
npx shadcn-ui@latest add table -y
npx shadcn-ui@latest add tabs -y
npx shadcn-ui@latest add chart -y

# Step 5: Install Framer Motion
echo "🎬 Installing Framer Motion..."
npm install framer-motion

# Step 6: Install Magic SDK
echo "✨ Installing Magic SDK..."
npm install magic-sdk

# Step 7: Install Clerk
echo "🔐 Installing Clerk..."
npm install @clerk/clerk-react

# Step 8: Install other dependencies
echo "📚 Installing other dependencies..."
npm install axios react-router-dom zustand react-query

# Step 9: Create environment file
echo "⚙️ Creating environment file..."
cat > .env.local << EOF
VITE_API_URL=http://localhost:8000
VITE_MAGIC_API_KEY=ba301aad6182f9aa174e28f9230db849d4bce037a3ff0fc706b753b324e77c17
VITE_CLERK_PUBLISHABLE_KEY=your-clerk-key
MAILTRAP_API_TOKEN=your-mailtrap-token
EOF

echo "✅ Frontend setup complete!"
echo "📝 Update .env.local with your API keys"
echo "🚀 Run 'npm run dev' to start development server"
```

### Run Setup Script

```bash
chmod +x setup-frontend.sh
./setup-frontend.sh
```

---

## Project Structure

After setup, your project should look like:

```
ai-seo-frontend/
├── src/
│   ├── components/
│   │   ├── ui/                    # shadcn components
│   │   ├── MagicLogin.tsx
│   │   ├── ClerkLogin.tsx
│   │   ├── AnimatedCard.tsx
│   │   └── Dashboard.tsx
│   ├── lib/
│   │   ├── magic.ts
│   │   ├── api.ts
│   │   └── utils.ts
│   ├── pages/
│   │   ├── Login.tsx
│   │   ├── Dashboard.tsx
│   │   └── Settings.tsx
│   ├── App.tsx
│   └── main.tsx
├── .env.local
├── package.json
├── tsconfig.json
└── vite.config.ts
```

---

## Step 10: Create API Client

```typescript
// lib/api.ts
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
```

---

## Step 11: Create Dashboard Component

```typescript
// components/Dashboard.tsx
import { motion } from 'framer-motion';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

export function Dashboard() {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.5 },
    },
  };

  return (
    <motion.div
      variants={containerVariants}
      initial="hidden"
      animate="visible"
      className="p-8"
    >
      <motion.h1 variants={itemVariants} className="text-4xl font-bold mb-8">
        SEO Dashboard
      </motion.h1>

      <motion.div
        variants={itemVariants}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4"
      >
        <Card className="p-6">
          <h3 className="text-lg font-semibold">Total Keywords</h3>
          <p className="text-3xl font-bold mt-2">1,234</p>
        </Card>

        <Card className="p-6">
          <h3 className="text-lg font-semibold">Avg Ranking</h3>
          <p className="text-3xl font-bold mt-2">12.5</p>
        </Card>

        <Card className="p-6">
          <h3 className="text-lg font-semibold">Organic Traffic</h3>
          <p className="text-3xl font-bold mt-2">45.2K</p>
        </Card>

        <Card className="p-6">
          <h3 className="text-lg font-semibold">Backlinks</h3>
          <p className="text-3xl font-bold mt-2">892</p>
        </Card>
      </motion.div>
    </motion.div>
  );
}
```

---

## Step 12: Start Development Server

```bash
# Start Vite dev server
npm run dev

# Or for Next.js
npm run dev

# Or for Create React App
npm start
```

---

## Environment Variables Template

Create `.env.local`:

```bash
# API
VITE_API_URL=http://localhost:8000
VITE_API_TIMEOUT=30000

# Authentication
VITE_MAGIC_API_KEY=ba301aad6182f9aa174e28f9230db849d4bce037a3ff0fc706b753b324e77c17
VITE_CLERK_PUBLISHABLE_KEY=your-clerk-key

# Email
MAILTRAP_API_TOKEN=your-mailtrap-token

# Analytics
VITE_ANALYTICS_ID=your-analytics-id

# Feature Flags
VITE_ENABLE_MAGIC_AUTH=true
VITE_ENABLE_CLERK_AUTH=false
```

---

## Troubleshooting

### shadcn/ui not found

```bash
# Reinstall
npm install shadcn-ui
npx shadcn-ui@latest init
```

### Framer Motion animations not working

```bash
# Check installation
npm list framer-motion

# Reinstall if needed
npm install framer-motion@latest
```

### Magic authentication failing

```bash
# Verify API key
echo $VITE_MAGIC_API_KEY

# Check Magic dashboard
# https://dashboard.magic.link
```

### Clerk not initializing

```bash
# Verify publishable key
echo $VITE_CLERK_PUBLISHABLE_KEY

# Check Clerk dashboard
# https://dashboard.clerk.com
```

---

## Next Steps

1. ✓ Create React project
2. ✓ Install shadcn/ui
3. ✓ Install Framer Motion
4. ✓ Setup Magic authentication
5. ✓ Setup Clerk authentication
6. ✓ Install MCPs (Motion Dev, Mailtrap)
7. ✓ Create API client
8. ✓ Build dashboard components
9. ✓ Start development server
10. ✓ Deploy to Vercel

Your frontend is ready for development!
