# External Repository Architecture Analysis

**Analysis Date:** May 1, 2026  
**Analyzed Repositories:** 4 SEO/AI Agency Projects  
**Purpose:** Understand architecture patterns and best practices for AI SEO Agent SaaS platform

---

## Executive Summary

Four external repositories were analyzed to identify architectural patterns, technology choices, and implementation strategies for AI-powered SEO agencies:

1. **kraft-agency-website** - NextJS 15 multi-location agency website
2. **SEO-AGENCY-IN-A-BOX** - Claude Code-based self-orchestrating SEO agency (12 teams, 75 agents)
3. **ai-agency-claude** - AI Agency Command Center (5 parallel audit teams)
4. **seo-geo-audit** - Professional SEO/GEO audit framework

---

## Repository 1: kraft-agency-website

### Overview
A complete NextJS 15 website for Kraft Agency (AI-powered digital marketing agency serving Galway, Ireland).

### Architecture Pattern: **Multi-Tenant Dynamic Content Generation**

#### Tech Stack
- **Frontend:** NextJS 15 App Router, TypeScript, Tailwind CSS
- **Database:** Prisma ORM with PostgreSQL
- **Deployment:** Vercel (primary), Digital Ocean, AWS Amplify, Netlify, Railway
- **Content:** JSON-based data files + dynamic routing

#### Key Architectural Decisions

1. **Dynamic Routing Strategy**
   ```
   /services/[service]/[location]
   /locations/[location]
   /services/[service]
   ```
   - Generates 500+ pages from 12 services × 48 locations
   - Static generation at build time for performance
   - Reduces code duplication through parameterized templates

2. **Data Organization**
   ```
   data/
   ├── business-profile.json      # Company metadata
   ├── locations.json             # 48 locations with metadata
   ├── service-schema-template.json # 12 services
   pages/
   ├── [40+ service+location JSON files]
   ```
   - Separation of concerns: data vs. presentation
   - JSON-first approach enables easy updates without code changes
   - Pre-generated pages for each service+location combination

3. **Database Schema (Prisma)**
   - `ContactForm` - Lead capture with status tracking
   - `QuoteRequest` - Detailed project information
   - `PageView` - Analytics tracking
   - Minimal schema focused on business operations

4. **SEO Optimization Built-In**
   - Unique meta tags for 500+ pages
   - Open Graph tags for social sharing
   - Auto-generated sitemap.ts
   - Robots.txt configuration
   - Structured data (LocalBusiness schema ready)
   - Image optimization via Next.js Image component

#### Performance Optimizations
- Static Site Generation (SSG) for most pages
- Image optimization with Next.js
- Code splitting automatic with Next.js
- Tailwind CSS for minimal CSS payload

#### Scalability Approach
- **Horizontal:** Add more services/locations via JSON files
- **Vertical:** Database connection pooling for form submissions
- **Content:** Pre-generated pages reduce server load

#### Lessons for Your Platform
- ✅ JSON-based data management for easy updates
- ✅ Dynamic routing reduces code duplication
- ✅ SEO optimization as first-class concern
- ✅ Separation of data and presentation layers
- ✅ Static generation for performance

---

## Repository 2: SEO-AGENCY-IN-A-BOX

### Overview
A complete AI-powered SEO agency with 12 teams and 75 agents running inside Claude Code. Self-orchestrating with Firecrawl + Tavily integration.

### Architecture Pattern: **Agent-Based Orchestration with MCP Servers**

#### Tech Stack
- **Agent Framework:** Claude Code (Claude AI)
- **Web Crawling:** Firecrawl MCP server
- **AI Research:** Tavily MCP server
- **Knowledge Base:** Obsidian vault (markdown-based)
- **Deployment:** Claude Code (VS Code extension, CLI, desktop)

#### Key Architectural Decisions

1. **12 Specialized Teams Structure**
   ```
   SEO Agency
   ├── Intelligence Team (research, SERP analysis)
   ├── Technical Audit Team (crawl, schema, performance)
   ├── Content Analysis Team (gaps, optimization)
   ├── Competitor Research Team (benchmarking)
   ├── AEO Team (Answer Engine Optimization)
   ├── Link Building Team (backlink strategy)
   ├── Local SEO Team (location optimization)
   ├── Reporting Team (synthesis, prioritization)
   └── 4 more specialized teams
   ```

2. **MCP Server Integration**
   ```json
   {
     "mcpServers": {
       "firecrawl": {
         "command": "npx",
         "args": ["-y", "firecrawl-mcp"],
         "env": { "FIRECRAWL_API_KEY": "..." }
       },
       "tavily": {
         "command": "npx",
         "args": ["-y", "tavily-mcp@latest"],
         "env": { "TAVILY_API_KEY": "..." }
       }
     }
   }
   ```
   - MCP servers provide tool access to Claude
   - Firecrawl for real website crawling
   - Tavily for AI-powered research

3. **Self-Orchestration Pattern**
   - Single command: `go` triggers entire agency
   - Parallel execution of all 12 teams
   - Automatic synthesis into master report
   - Quality gate verification on all deliverables

4. **Knowledge Management**
   - Obsidian vault stores all research
   - Markdown-based for version control
   - Session persistence across runs
   - Builds on previous work automatically

5. **Output Generation**
   - Master report with all findings
   - Prioritized recommendations
   - Copy-paste ready solutions
   - Expected impact metrics

#### Unique Features
- **AEO Focus:** Optimizes for AI Overviews, Perplexity, ChatGPT Search
- **Quality Gate:** Verifies E-E-A-T alignment, data accuracy, specificity
- **Real Data:** Crawls actual websites, not guesswork
- **Cost Efficiency:** Free tier: 500 Firecrawl credits/month, 1,000 Tavily searches/month

#### Scalability Approach
- **Horizontal:** Add more specialized teams
- **Vertical:** Increase crawl depth and research scope
- **Cost:** Managed through API credit limits

#### Lessons for Your Platform
- ✅ Agent-based orchestration for complex workflows
- ✅ MCP servers for tool integration
- ✅ Parallel execution of independent tasks
- ✅ Quality gates for output validation
- ✅ Knowledge persistence across sessions
- ✅ AEO as emerging optimization dimension
- ✅ Real data crawling vs. API-only approach

---

## Repository 3: ai-agency-claude

### Overview
AI Agency Command Center orchestrating 5 specialized AI teams (Marketing, Sales, Legal, Reputation, GEO/SEO) into a unified zero-employee agency.

### Architecture Pattern: **Parallel Multi-Dimensional Audit with Composite Scoring**

#### Tech Stack
- **Agent Framework:** Claude Code
- **Tool Suites:** 5 independent tool suites (Marketing, Sales, Legal, Reputation, GEO/SEO)
- **Output:** Markdown reports + PDF proposals
- **Installation:** Bash script (one-command setup)

#### Key Architectural Decisions

1. **5 Parallel Audit Teams**
   ```
   /agency onboard <url>
        │
        ├─ Marketing Agent (25% weight)
        ├─ Sales Agent (20% weight)
        ├─ Legal Agent (15% weight)
        ├─ Reputation Agent (20% weight)
        └─ GEO/SEO Agent (20% weight)
        │
        ▼
   Composite Score (0-100)
   ```

2. **Weighted Scoring System**
   - Marketing: 25% (copy, SEO, funnels, ads, email, conversion)
   - Sales: 20% (company research, decision makers, proposals)
   - Legal: 15% (contracts, compliance, GDPR, CCPA, ADA)
   - Reputation: 20% (brand monitoring, review management)
   - GEO/SEO: 20% (technical, on-page, local, entity signals)

3. **Command Interface**
   ```
   /agency onboard <url>        # Full audit (all 5 teams)
   /agency quick <url>          # 60-second snapshot
   /agency propose <business>   # Unified proposal
   /agency pipeline             # Prospect pipeline
   /agency client <name>        # Client history
   /agency status               # Dashboard
   /agency report-pdf           # PDF generation
   /agency stack                # Tool suite status
   ```

4. **Output Generation**
   - `AGENCY-ONBOARD-[Company].md` - Full audit report
   - `AGENCY-PROPOSAL-[Client].md` - Service proposal
   - `AGENCY-REPORT.pdf` - Client-ready PDF
   - Terminal output for quick decisions

5. **Tool Suite Architecture**
   - Each suite is independent (can be used standalone)
   - Command Center coordinates them
   - Unified deliverables from separate tools
   - Modular design for extensibility

#### Unique Features
- **One-Command Install:** Bash script setup
- **Parallel Execution:** All 5 teams run simultaneously
- **Composite Scoring:** Weighted multi-dimensional assessment
- **Professional Output:** PDF reports for client delivery
- **Prospect Pipeline:** Track multiple clients
- **Modular Tool Suites:** Use independently or together

#### Scalability Approach
- **Horizontal:** Add more audit dimensions (new tool suites)
- **Vertical:** Increase depth of each audit team
- **Extensibility:** Each tool suite can be enhanced independently

#### Lessons for Your Platform
- ✅ Parallel execution of independent audit teams
- ✅ Weighted composite scoring for multi-dimensional assessment
- ✅ Modular tool suite architecture
- ✅ Professional PDF report generation
- ✅ Command-based interface for ease of use
- ✅ Client pipeline management
- ✅ Separation of concerns (each team independent)

---

## Repository 4: seo-geo-audit

### Overview
Professional SEO and GEO audit framework for teams needing more than technical checklists. Focuses on AI visibility, entity signals, and trust.

### Architecture Pattern: **Unified Audit Framework with Multi-Dimensional Assessment**

#### Tech Stack
- **Framework:** Skill-based (Claude Code compatible)
- **External APIs:** SERPAPI (optional, for search enrichment)
- **Output:** Multiple audit modes (Boss, Operator, Specialist)
- **Knowledge Base:** Markdown-based documentation

#### Key Architectural Decisions

1. **Multi-Dimensional Audit Structure**
   ```
   SEO GEO Audit
   ├── Technical SEO
   │   ├── Crawlability
   │   ├── Performance
   │   ├── Security
   │   └── Schema
   ├── On-Page SEO
   │   ├── Title & Meta
   │   ├── Intent Match
   │   ├── Internal Links
   │   └── Media
   ├── GEO Readiness
   │   ├── Answer-First
   │   ├── Extractability
   │   ├── AI Signals
   │   └── llms.txt
   ├── Trust & EEAT
   │   ├── Author Signals
   │   └── Editorial Clarity
   ├── Entity & Authority
   │   ├── Brand Identity
   │   └── sameAs / Schema
   ├── Off-site Mentions
   │   ├── LinkedIn
   │   ├── Reddit
   │   ├── YouTube
   │   └── Wikipedia / Wikidata
   └── Platform Fit
       ├── ChatGPT
       ├── Perplexity
       ├── Gemini
       └── Google AIO / Bing
   ```

2. **Three Output Modes**
   - **Boss Mode:** Executive summary with prioritized actions
   - **Operator Mode:** Detailed findings with P0/P1/P2 prioritization
   - **Specialist Mode:** Deep technical analysis

3. **Minimal Credentials Approach**
   - No credentials required for direct page analysis
   - Optional SERPAPI for search enrichment
   - Graceful degradation when APIs unavailable
   - Clear separation of observed vs. assumed data

4. **AI Visibility Focus**
   - Answer Engine Optimization (AEO) as core concern
   - Platform-specific optimization (ChatGPT, Perplexity, Gemini)
   - Entity signals and brand recognition
   - Off-site mention tracking

5. **Evidence-Based Findings**
   - Observable site evidence prioritized
   - Clear distinction between verified and unverified
   - No implication of private analytics access
   - Transparent about data sources

#### Unique Features
- **GEO + SEO Integration:** Not just technical SEO
- **AI Visibility:** Optimizes for answer engines, not just Google
- **EEAT Focus:** Trust and expertise signals
- **Entity Management:** Brand identity and sameAs relationships
- **Off-site Signals:** LinkedIn, Reddit, YouTube, Wikipedia
- **Multiple Output Modes:** Flexible reporting for different audiences

#### Scalability Approach
- **Horizontal:** Add more audit dimensions
- **Vertical:** Increase depth of each dimension
- **Extensibility:** Optional API integrations

#### Lessons for Your Platform
- ✅ Multi-dimensional audit framework
- ✅ GEO (Answer Engine Optimization) as core concern
- ✅ Multiple output modes for different audiences
- ✅ Entity and authority signals
- ✅ Off-site mention tracking
- ✅ Platform-specific optimization
- ✅ Evidence-based findings with transparency

---

## Cross-Repository Pattern Analysis

### Common Architectural Patterns

#### 1. **Modular Team/Agent Structure**
All three agent-based projects (SEO-AGENCY-IN-A-BOX, ai-agency-claude, seo-geo-audit) use specialized teams:
- Each team handles one dimension
- Teams can run in parallel
- Results synthesized into unified output
- Enables scalability through team addition

#### 2. **Multi-Dimensional Assessment**
All projects assess multiple dimensions:
- Technical SEO
- On-page SEO
- Content quality
- Entity/authority signals
- AI visibility (emerging)
- Off-site signals

#### 3. **Data-Driven Approach**
- Real website crawling (Firecrawl)
- API integrations for research (Tavily, SERPAPI)
- Observable evidence prioritized
- Transparent about data sources

#### 4. **Output Flexibility**
- Multiple output formats (markdown, PDF, terminal)
- Multiple output modes (executive, detailed, specialist)
- Copy-paste ready recommendations
- Professional client-ready deliverables

#### 5. **Knowledge Persistence**
- Markdown-based knowledge bases
- Session persistence across runs
- Version control friendly
- Builds on previous work

#### 6. **Scalability Through Composition**
- Independent modules/teams
- Parallel execution
- Modular tool suites
- Easy to add new dimensions

### Technology Stack Patterns

| Component | kraft-agency | SEO-AGENCY-BOX | ai-agency-claude | seo-geo-audit |
|-----------|--------------|----------------|------------------|---------------|
| **Frontend** | NextJS 15 | Claude Code | Claude Code | Claude Code |
| **Agent Framework** | N/A | Claude AI | Claude AI | Claude AI |
| **Web Crawling** | N/A | Firecrawl | N/A | Direct page access |
| **Research** | N/A | Tavily | N/A | SERPAPI (optional) |
| **Database** | PostgreSQL | Obsidian vault | Markdown files | Markdown files |
| **Deployment** | Vercel/Cloud | Claude Code | Claude Code | Claude Code |
| **Output** | Web pages | Markdown + PDF | Markdown + PDF | Markdown |

### Emerging Patterns

#### 1. **Answer Engine Optimization (AEO)**
- SEO-AGENCY-IN-A-BOX: Dedicated AEO team
- seo-geo-audit: Platform-specific optimization (ChatGPT, Perplexity, Gemini)
- **Implication:** Traditional SEO + AI visibility becoming dual concern

#### 2. **Entity-First Approach**
- seo-geo-audit: Entity signals, sameAs relationships, brand identity
- ai-agency-claude: Reputation and brand monitoring
- **Implication:** Entity management as core SEO strategy

#### 3. **Off-Site Signal Tracking**
- seo-geo-audit: LinkedIn, Reddit, YouTube, Wikipedia mentions
- **Implication:** SEO extends beyond owned properties

#### 4. **Composite Scoring**
- ai-agency-claude: Weighted multi-dimensional scoring
- **Implication:** Single score from multiple dimensions for executive decision-making

#### 5. **MCP Server Integration**
- SEO-AGENCY-IN-A-BOX: Firecrawl + Tavily MCP servers
- **Implication:** Standardized tool integration pattern for Claude Code

---

## Recommendations for Your AI SEO Agent SaaS Platform

### 1. **Adopt Multi-Dimensional Audit Framework**
- Current: 6 specialized analyzers (on-page, technical, keyword, content, backlink, competitor)
- Recommended: Expand to include:
  - ✅ AEO (Answer Engine Optimization)
  - ✅ Entity signals and authority
  - ✅ Off-site mention tracking
  - ✅ Platform-specific optimization (ChatGPT, Perplexity, Gemini)

### 2. **Implement Composite Scoring**
- Current: Individual analyzer scores
- Recommended: Weighted composite score across all dimensions
- Pattern: ai-agency-claude approach (25% marketing, 20% sales, etc.)

### 3. **Add Knowledge Persistence Layer**
- Current: Database-only storage
- Recommended: Add markdown-based knowledge vault
- Pattern: SEO-AGENCY-IN-A-BOX approach (Obsidian vault)
- Benefit: Version control, session persistence, transparency

### 4. **Implement Parallel Agent Execution**
- Current: Sequential agent execution
- Recommended: Parallel execution of independent agents
- Pattern: ai-agency-claude approach (5 teams in parallel)
- Benefit: Faster execution, better resource utilization

### 5. **Add MCP Server Integration**
- Current: Direct API integrations
- Recommended: Standardize on MCP servers
- Pattern: SEO-AGENCY-IN-A-BOX approach (Firecrawl, Tavily)
- Benefit: Standardized tool integration, easier extensibility

### 6. **Implement Multiple Output Modes**
- Current: Single output format
- Recommended: Boss/Operator/Specialist modes
- Pattern: seo-geo-audit approach
- Benefit: Flexible reporting for different audiences

### 7. **Add Real Website Crawling**
- Current: API-only approach
- Recommended: Add Firecrawl integration for real crawling
- Pattern: SEO-AGENCY-IN-A-BOX approach
- Benefit: Real data vs. guesswork, more accurate analysis

### 8. **Implement Evidence-Based Findings**
- Current: Recommendations based on analysis
- Recommended: Clear distinction between observed and assumed
- Pattern: seo-geo-audit approach
- Benefit: Transparency, client trust, accuracy

### 9. **Add Professional Report Generation**
- Current: JSON/markdown output
- Recommended: Client-ready PDF reports
- Pattern: ai-agency-claude approach
- Benefit: Professional deliverables, client satisfaction

### 10. **Implement Command-Based Interface**
- Current: API-based interface
- Recommended: Add command-based interface for ease of use
- Pattern: ai-agency-claude approach (`/agency onboard <url>`)
- Benefit: Easier for non-technical users, faster onboarding

---

## Implementation Priority

### Phase 1 (Immediate - Next Sprint)
1. Add AEO dimension to audit framework
2. Implement composite scoring system
3. Add markdown-based knowledge vault

### Phase 2 (Short Term - 2-3 Sprints)
1. Implement parallel agent execution
2. Add Firecrawl integration for real crawling
3. Add multiple output modes (Boss/Operator/Specialist)

### Phase 3 (Medium Term - 4-6 Sprints)
1. Implement MCP server integration
2. Add professional PDF report generation
3. Add command-based interface

### Phase 4 (Long Term - 7+ Sprints)
1. Add off-site mention tracking
2. Implement entity management system
3. Add platform-specific optimization (ChatGPT, Perplexity, Gemini)

---

## Conclusion

The four analyzed repositories demonstrate mature patterns for AI-powered SEO agencies:

1. **kraft-agency-website** shows how to build scalable multi-location content platforms
2. **SEO-AGENCY-IN-A-BOX** demonstrates agent orchestration with real data crawling
3. **ai-agency-claude** shows composite scoring and parallel execution patterns
4. **seo-geo-audit** demonstrates multi-dimensional audit frameworks with AEO focus

Key takeaways for your platform:
- ✅ Multi-dimensional assessment is standard
- ✅ Parallel execution improves performance
- ✅ AEO is becoming as important as traditional SEO
- ✅ Entity signals and off-site mentions matter
- ✅ Real data crawling beats API-only approaches
- ✅ Multiple output modes serve different audiences
- ✅ Knowledge persistence enables continuous improvement

---

**Analysis Complete**  
**Next Step:** Review recommendations and prioritize implementation
