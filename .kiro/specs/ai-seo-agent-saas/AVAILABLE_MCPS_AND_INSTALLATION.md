# Available MCPs and Installation Guide
## AI SEO Agent SaaS Platform

---

## Overview

There are **100+ open-source MCP servers** available in the community. However, **most are not directly applicable** to your SEO platform. Below is a curated list of MCPs that ARE relevant, plus instructions on how to find and install them.

---

## Available MCPs Relevant to Your Platform

### 1. **Database MCPs** ✓ AVAILABLE

#### PostgreSQL MCP (Archived - Reference Only)
```
Repository: modelcontextprotocol/servers
Status: Archived (reference implementation)
Purpose: Database operations
Note: Use as reference to build custom Neon DB MCP
```

#### MySQL MCP Server
```
Repository: designcomputer/mysql_mcp_server
GitHub: https://github.com/designcomputer/mysql_mcp_server
Purpose: MySQL database interaction
Compatibility: Can be adapted for PostgreSQL
Installation:
  git clone https://github.com/designcomputer/mysql_mcp_server.git
  cd mysql_mcp_server
  pip install -r requirements.txt
```

#### SQLite MCP (Archived - Reference)
```
Repository: modelcontextprotocol/servers
Status: Archived (reference implementation)
Purpose: SQLite database operations
Note: Use as reference for Neon DB MCP
```

### 2. **Web & Search MCPs** ✓ AVAILABLE

#### Fetch MCP (Official Reference)
```
Repository: modelcontextprotocol/servers
GitHub: https://github.com/modelcontextprotocol/servers/tree/main/src/fetch
Purpose: Web content fetching and conversion
Installation:
  git clone https://github.com/modelcontextprotocol/servers.git
  cd servers/src/fetch
  npm install
  npm run build
```

#### Brave Search MCP (Archived - Replaced)
```
Repository: modelcontextprotocol/servers
Status: Archived (replaced by official server)
Purpose: Web search using Brave API
Note: Check for newer implementation
```

#### Tavily MCP
```
Repository: habitoai/awesome-mcp-servers
Purpose: Real-time web search and data extraction
GitHub: Search "Tavily MCP" on GitHub
Installation: Follow Tavily's documentation
```

#### Exa MCP Server
```
Repository: habitoai/awesome-mcp-servers
Purpose: Web search with Exa API
GitHub: Search "Exa MCP" on GitHub
Installation: Follow Exa's documentation
```

#### Perplexity MCP
```
Repository: habitoai/awesome-mcp-servers
Purpose: AI search results and citations
GitHub: Search "Perplexity MCP" on GitHub
Installation: Follow Perplexity's documentation
```

### 3. **File System & Storage MCPs** ✓ AVAILABLE

#### Filesystem MCP (Official Reference)
```
Repository: modelcontextprotocol/servers
GitHub: https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem
Purpose: Secure file operations
Installation:
  git clone https://github.com/modelcontextprotocol/servers.git
  cd servers/src/filesystem
  npm install
  npm run build
```

#### Git MCP (Official Reference)
```
Repository: modelcontextprotocol/servers
GitHub: https://github.com/modelcontextprotocol/servers/tree/main/src/git
Purpose: Git repository operations
Installation:
  git clone https://github.com/modelcontextprotocol/servers.git
  cd servers/src/git
  npm install
  npm run build
```

### 4. **AI & LLM MCPs** ✓ AVAILABLE

#### E2B MCP
```
Repository: habitoai/awesome-mcp-servers
Purpose: Run code with E2B sandboxes
GitHub: Search "E2B MCP" on GitHub
Installation: Follow E2B's documentation
```

#### Riza MCP
```
Repository: habitoai/awesome-mcp-servers
Purpose: Secure code execution
GitHub: Search "Riza MCP" on GitHub
Installation: Follow Riza's documentation
```

#### ForeverVM MCP
```
Repository: habitoai/awesome-mcp-servers
Purpose: Stateful code execution
GitHub: Search "ForeverVM MCP" on GitHub
Installation: Follow ForeverVM's documentation
```

### 5. **Communication MCPs** ✓ AVAILABLE

#### Slack MCP (Maintained by Zencoder)
```
Repository: modelcontextprotocol/servers (archived)
Maintained by: Zencoder
Purpose: Slack channel management and messaging
GitHub: Search "Slack MCP Zencoder" on GitHub
Installation: Follow Zencoder's documentation
```

#### AgentMail MCP Toolkit
```
Repository: habitoai/awesome-mcp-servers
Purpose: Email inbox management
GitHub: Search "AgentMail MCP" on GitHub
Installation: Follow AgentMail's documentation
```

### 6. **Data & Analytics MCPs** ✓ AVAILABLE

#### Meilisearch MCP
```
Repository: habitoai/awesome-mcp-servers
Purpose: Full-text search and analytics
GitHub: Search "Meilisearch MCP" on GitHub
Installation: Follow Meilisearch's documentation
```

#### ADX MCP Server
```
Repository: habitoai/awesome-mcp-servers
Purpose: Azure Data Explorer queries
GitHub: Search "ADX MCP" on GitHub
Installation: Follow ADX's documentation
```

### 7. **Memory & Knowledge MCPs** ✓ AVAILABLE

#### Memory MCP (Official Reference)
```
Repository: modelcontextprotocol/servers
GitHub: https://github.com/modelcontextprotocol/servers/tree/main/src/memory
Purpose: Knowledge graph-based persistent memory
Installation:
  git clone https://github.com/modelcontextprotocol/servers.git
  cd servers/src/memory
  npm install
  npm run build
```

#### MCP Memory Service
```
Repository: doobidoo/mcp-memory-service
GitHub: https://github.com/doobidoo/mcp-memory-service
Purpose: Persistent memory for AI agents
Installation:
  git clone https://github.com/doobidoo/mcp-memory-service.git
  cd mcp-memory-service
  pip install -r requirements.txt
```

### 8. **Monitoring & Observability MCPs** ✓ AVAILABLE

#### Metoro MCP Server
```
Repository: habitoai/awesome-mcp-servers
Purpose: Kubernetes cluster monitoring
GitHub: Search "Metoro MCP" on GitHub
Installation: Follow Metoro's documentation
```

#### Langfuse MCP Server
```
Repository: habitoai/awesome-mcp-servers
Purpose: LLM prompt management and monitoring
GitHub: Search "Langfuse MCP" on GitHub
Installation: Follow Langfuse's documentation
```

### 9. **Cloud Platform MCPs** ✓ AVAILABLE

#### Amazon Bedrock Nova Canvas MCP
```
Repository: habitoai/awesome-mcp-servers
Purpose: AWS Bedrock image generation
GitHub: Search "Bedrock Nova Canvas MCP" on GitHub
Installation: Follow AWS documentation
```

#### Alibaba Cloud Tablestore MCP
```
Repository: habitoai/awesome-mcp-servers
Purpose: Alibaba Cloud database operations
GitHub: Search "Alibaba Tablestore MCP" on GitHub
Installation: Follow Alibaba's documentation
```

#### Airtable MCP Server
```
Repository: habitoai/awesome-mcp-servers
Purpose: Airtable base operations
GitHub: Search "Airtable MCP" on GitHub
Installation: Follow Airtable's documentation
```

---

## MCPs NOT Available (Need Custom Build)

### Critical MCPs You Need to Build

1. **Google APIs MCP** ❌ NOT AVAILABLE
   - Search Console, Analytics, Ads, Business Profile
   - Status: No official MCP exists
   - Action: Build custom MCP

2. **SEO Tools MCP** ❌ NOT AVAILABLE
   - Ahrefs, SEMrush, Moz integration
   - Status: No official MCP exists
   - Action: Build custom MCP

3. **Content Management MCP** ❌ NOT AVAILABLE
   - WordPress, Shopify, Webflow, Wix
   - Status: No official MCP exists
   - Action: Build custom MCP

4. **Social Media MCP** ❌ NOT AVAILABLE
   - Twitter, LinkedIn, Facebook, Instagram, TikTok
   - Status: No official MCP exists
   - Action: Build custom MCP

5. **Cloudflare R2 MCP** ❌ NOT AVAILABLE
   - R2 storage operations
   - Status: No official MCP exists
   - Action: Build custom MCP

6. **Email/Notifications MCP** ❌ NOT AVAILABLE
   - SendGrid, Twilio, Slack integration
   - Status: No official MCP exists
   - Action: Build custom MCP

7. **Data Analysis MCP** ❌ NOT AVAILABLE
   - Ranking analysis, trend prediction
   - Status: No official MCP exists
   - Action: Build custom MCP

---

## How to Find More MCPs

### Official Resources

1. **MCP Registry** (Official)
   ```
   URL: https://mcp.directory/
   Description: Official registry of published MCP servers
   ```

2. **Awesome MCP Servers** (Community)
   ```
   URL: https://github.com/habitoai/awesome-mcp-servers
   Description: Curated list of 100+ MCP servers
   ```

3. **Official MCP Servers** (Reference)
   ```
   URL: https://github.com/modelcontextprotocol/servers
   Description: Official reference implementations
   ```

4. **FastMCP Directory**
   ```
   URL: https://fastmcp.me/
   Description: Directory of free MCP servers
   ```

---

## Installation Instructions

### Step 1: Find an MCP

```bash
# Option A: Browse official registry
https://mcp.directory/

# Option B: Search GitHub
https://github.com/search?q=mcp+server

# Option C: Check awesome lists
https://github.com/habitoai/awesome-mcp-servers
```

### Step 2: Clone the Repository

```bash
# Example: Fetch MCP
git clone https://github.com/modelcontextprotocol/servers.git
cd servers/src/fetch
```

### Step 3: Install Dependencies

```bash
# For Node.js MCPs
npm install

# For Python MCPs
pip install -r requirements.txt

# For other languages
# Follow the specific MCP's documentation
```

### Step 4: Build the MCP

```bash
# For Node.js MCPs
npm run build

# For Python MCPs
python setup.py build

# For other languages
# Follow the specific MCP's documentation
```

### Step 5: Configure in Your Project

```json
{
  "mcpServers": {
    "fetch": {
      "command": "node",
      "args": ["path/to/fetch/dist/index.js"],
      "env": {
        "API_KEY": "${API_KEY}"
      },
      "disabled": false,
      "autoApprove": ["fetch_url"]
    }
  }
}
```

### Step 6: Test the MCP

```bash
# Start your application
python main.py

# Test MCP connection
curl http://localhost:8000/mcp/fetch
```

---

## Recommended Installation Plan

### Phase 1: Use Available MCPs (Weeks 1-2)

Install these official/community MCPs:

```bash
# 1. Fetch MCP (web content)
git clone https://github.com/modelcontextprotocol/servers.git
cd servers/src/fetch
npm install && npm run build

# 2. Filesystem MCP (file operations)
cd ../filesystem
npm install && npm run build

# 3. Git MCP (version control)
cd ../git
npm install && npm run build

# 4. Memory MCP (persistent memory)
cd ../memory
npm install && npm run build
```

### Phase 2: Build Custom MCPs (Weeks 3-8)

Build these critical custom MCPs:

```bash
# 1. Google APIs MCP
mkdir -p mcp_servers/google_apis
# Build custom implementation

# 2. SEO Tools MCP
mkdir -p mcp_servers/seo_tools
# Build custom implementation

# 3. Content Management MCP
mkdir -p mcp_servers/content_management
# Build custom implementation

# 4. Social Media MCP
mkdir -p mcp_servers/social_media
# Build custom implementation

# 5. Cloudflare R2 MCP
mkdir -p mcp_servers/r2_storage
# Build custom implementation

# 6. Notifications MCP
mkdir -p mcp_servers/notifications
# Build custom implementation

# 7. Data Analysis MCP
mkdir -p mcp_servers/data_analysis
# Build custom implementation
```

### Phase 3: Advanced MCPs (Weeks 9-12)

Build these advanced MCPs:

```bash
# 1. Monitoring & Logging MCP
mkdir -p mcp_servers/monitoring
# Build custom implementation

# 2. Advanced Analytics MCP
mkdir -p mcp_servers/advanced_analytics
# Build custom implementation
```

---

## Custom MCP Template

### Python MCP Template

```python
# mcp_servers/google_apis/server.py
from mcp.server import Server
from mcp.types import Tool, TextContent
import json

class GoogleAPIsMCP:
    def __init__(self):
        self.server = Server("google-apis")
        self.register_tools()
    
    def register_tools(self):
        @self.server.call_tool()
        def get_search_console_data(
            site_url: str,
            start_date: str,
            end_date: str
        ) -> TextContent:
            """Fetch Search Console data"""
            try:
                # Implementation
                result = self._fetch_search_console(site_url, start_date, end_date)
                return TextContent(type="text", text=json.dumps(result))
            except Exception as e:
                return TextContent(type="text", text=f"Error: {str(e)}")
    
    def _fetch_search_console(self, site_url, start_date, end_date):
        # Implementation here
        pass
    
    async def run(self):
        async with self.server:
            await self.server.wait_for_shutdown()

if __name__ == "__main__":
    import asyncio
    mcp = GoogleAPIsMCP()
    asyncio.run(mcp.run())
```

### Node.js MCP Template

```typescript
// mcp_servers/google_apis/src/index.ts
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { CallToolRequestSchema, Tool } from "@modelcontextprotocol/sdk/types.js";

const server = new Server({
  name: "google-apis",
  version: "1.0.0",
});

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  if (request.params.name === "get_search_console_data") {
    const { site_url, start_date, end_date } = request.params.arguments as {
      site_url: string;
      start_date: string;
      end_date: string;
    };
    
    try {
      const result = await fetchSearchConsoleData(site_url, start_date, end_date);
      return {
        content: [
          {
            type: "text",
            text: JSON.stringify(result),
          },
        ],
      };
    } catch (error) {
      return {
        content: [
          {
            type: "text",
            text: `Error: ${error}`,
          },
        ],
        isError: true,
      };
    }
  }
  
  throw new Error(`Unknown tool: ${request.params.name}`);
});

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
}

main().catch(console.error);
```

---

## Configuration Example

### mcp.json for Your Project

```json
{
  "mcpServers": {
    "fetch": {
      "command": "node",
      "args": ["./mcp_servers/fetch/dist/index.js"],
      "env": {},
      "disabled": false,
      "autoApprove": ["fetch_url", "fetch_content"]
    },
    "filesystem": {
      "command": "node",
      "args": ["./mcp_servers/filesystem/dist/index.js"],
      "env": {
        "ALLOWED_PATHS": "/app/data,/app/uploads"
      },
      "disabled": false,
      "autoApprove": ["read_file", "list_directory"]
    },
    "git": {
      "command": "node",
      "args": ["./mcp_servers/git/dist/index.js"],
      "env": {},
      "disabled": false,
      "autoApprove": ["get_repository_status"]
    },
    "memory": {
      "command": "node",
      "args": ["./mcp_servers/memory/dist/index.js"],
      "env": {},
      "disabled": false,
      "autoApprove": ["add_memory", "query_memory"]
    },
    "google-apis": {
      "command": "python",
      "args": ["-m", "mcp_servers.google_apis"],
      "env": {
        "GOOGLE_SERVICE_ACCOUNT": "${GOOGLE_SERVICE_ACCOUNT}",
        "GOOGLE_PROJECT_ID": "${GOOGLE_PROJECT_ID}"
      },
      "disabled": false,
      "autoApprove": ["get_search_console_data", "get_analytics_data"]
    },
    "seo-tools": {
      "command": "python",
      "args": ["-m", "mcp_servers.seo_tools"],
      "env": {
        "AHREFS_API_KEY": "${AHREFS_API_KEY}",
        "SEMRUSH_API_KEY": "${SEMRUSH_API_KEY}",
        "MOZ_API_KEY": "${MOZ_API_KEY}"
      },
      "disabled": false,
      "autoApprove": ["get_backlinks", "get_keywords"]
    },
    "content-management": {
      "command": "python",
      "args": ["-m", "mcp_servers.content_management"],
      "env": {
        "WORDPRESS_API_KEY": "${WORDPRESS_API_KEY}",
        "SHOPIFY_API_KEY": "${SHOPIFY_API_KEY}",
        "WEBFLOW_API_KEY": "${WEBFLOW_API_KEY}"
      },
      "disabled": false,
      "autoApprove": ["create_post", "publish_post"]
    },
    "r2-storage": {
      "command": "python",
      "args": ["-m", "mcp_servers.r2_storage"],
      "env": {
        "R2_ACCOUNT_ID": "${R2_ACCOUNT_ID}",
        "R2_ACCESS_KEY": "${R2_ACCESS_KEY}",
        "R2_SECRET_KEY": "${R2_SECRET_KEY}"
      },
      "disabled": false,
      "autoApprove": ["upload_file", "download_file"]
    },
    "notifications": {
      "command": "python",
      "args": ["-m", "mcp_servers.notifications"],
      "env": {
        "SENDGRID_API_KEY": "${SENDGRID_API_KEY}",
        "TWILIO_ACCOUNT_SID": "${TWILIO_ACCOUNT_SID}",
        "SLACK_BOT_TOKEN": "${SLACK_BOT_TOKEN}"
      },
      "disabled": false,
      "autoApprove": ["send_email", "send_notification"]
    }
  }
}
```

---

## Summary

### Available MCPs (Can Install Now)
- ✓ Fetch MCP (web content)
- ✓ Filesystem MCP (file operations)
- ✓ Git MCP (version control)
- ✓ Memory MCP (persistent memory)
- ✓ Slack MCP (messaging)
- ✓ Meilisearch MCP (search)
- ✓ And 20+ others

### Custom MCPs (Need to Build)
- ❌ Google APIs MCP
- ❌ SEO Tools MCP
- ❌ Content Management MCP
- ❌ Social Media MCP
- ❌ Cloudflare R2 MCP
- ❌ Notifications MCP
- ❌ Data Analysis MCP

### Recommended Approach

1. **Week 1**: Install available MCPs (Fetch, Filesystem, Git, Memory)
2. **Weeks 2-8**: Build custom MCPs for your specific needs
3. **Weeks 9-12**: Integrate and test all MCPs

---

## Next Steps

1. ✓ Review available MCPs
2. ✓ Clone and install official MCPs
3. ✓ Create custom MCP templates
4. ✓ Build custom MCPs for your platform
5. ✓ Configure mcp.json
6. ✓ Test and validate
7. ✓ Deploy to production

Ready to proceed with implementation tasks!
