# GStack Integration Guide
## AI SEO Agent SaaS Platform

---

## What is GStack?

**GStack** is Garry Tan's (Y Combinator CEO) open-source AI development framework that turns Claude Code into a virtual engineering team with 23 specialized skills.

### Key Features

- **23 Specialized Skills**: CEO, Designer, Eng Manager, Release Manager, Doc Engineer, QA, Security Officer, etc.
- **Slash Commands**: All tools accessible via simple `/command` syntax
- **Markdown-Based**: All configuration and workflows in Markdown
- **Free & Open Source**: MIT license
- **Production-Ready**: Used by Garry Tan to ship 3 production services in 60 days

### Why GStack for Your Project?

Your AI SEO platform needs:
- ✓ Autonomous AI agents (GStack provides agent framework)
- ✓ Code review and QA automation (GStack has /review, /qa)
- ✓ Release management (GStack has /ship, /land-and-deploy)
- ✓ Design consistency (GStack has /design-review, /design-consultation)
- ✓ Security audits (GStack has security officer skill)
- ✓ Documentation (GStack has /document-release)

---

## Installation

### Step 1: Prerequisites

```bash
# Required
- Claude Code (from Cursor or Claude Desktop)
- Git
- Bun v1.0+ (npm install -g bun)
- Node.js (Windows only)
```

### Step 2: Install GStack

```bash
# Clone gstack into Claude Code skills directory
git clone --single-branch --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack

# Navigate to directory
cd ~/.claude/skills/gstack

# Run setup
./setup
```

### Step 3: Configure Claude Code

Add to your `CLAUDE.md`:

```markdown
# GStack Configuration

Use the /browse skill from gstack for all web browsing.
Never use mcp__claude-in-chrome__* tools.

## Available Skills

- /office-hours - Describe what you're building
- /plan-ceo-review - Plan feature from CEO perspective
- /plan-eng-review - Plan feature from engineering perspective
- /plan-design-review - Plan feature from design perspective
- /design-consultation - Get design feedback
- /design-shotgun - Rapid design iteration
- /design-html - Generate HTML/CSS
- /review - Code review on any branch
- /ship - Ship a PR
- /land-and-deploy - Land and deploy changes
- /canary - Canary deployment
- /benchmark - Performance benchmarking
- /browse - Web browsing
- /connect-chrome - Connect to Chrome
- /qa - Full QA testing
- /qa-only - QA testing only
- /design-review - Design review
- /setup-browser-cookies - Setup browser cookies
- /setup-deploy - Setup deployment
- /setup-gbrain - Setup GBrain
- /retro - Retrospective
- /investigate - Investigate issues
- /document-release - Document release
- /codex - Code exploration
- /cso - Chief Security Officer
- /autoplan - Auto planning
```

---

## GStack Skills for Your Platform

### 1. **CEO Skills** (/office-hours, /plan-ceo-review)

**Use for**: Product planning and feature prioritization

```
/office-hours
Describe: "Building an AI SEO agent platform that autonomously optimizes websites for rankings"

Output:
- Product vision clarification
- Feature prioritization
- Market positioning
- Success metrics
```

### 2. **Engineering Skills** (/plan-eng-review, /review)

**Use for**: Architecture and code review

```
/plan-eng-review
For: "Multi-dimensional SEO optimization with 10 AI agents"

Output:
- Architecture recommendations
- Technology choices
- Scalability considerations
- Performance optimization
```

### 3. **Design Skills** (/design-consultation, /design-review, /design-html)

**Use for**: UI/UX and component design

```
/design-consultation
For: "SEO dashboard with real-time ranking updates"

Output:
- Design recommendations
- Component library
- Accessibility considerations
- User experience improvements
```

### 4. **QA Skills** (/qa, /qa-only)

**Use for**: Testing and quality assurance

```
/qa
URL: "https://staging.platform.com"

Output:
- Automated testing
- Bug detection
- Performance testing
- Security testing
```

### 5. **Security Skills** (/cso)

**Use for**: Security audits and compliance

```
/cso
For: "AI SEO Agent SaaS Platform"

Output:
- OWASP Top 10 audit
- STRIDE threat modeling
- Security recommendations
- Compliance checklist
```

### 6. **Release Skills** (/ship, /land-and-deploy, /canary)

**Use for**: Deployment and release management

```
/ship
Branch: "feature/ai-agent-orchestration"

Output:
- PR creation
- Automated testing
- Code review
- Deployment
```

### 7. **Documentation Skills** (/document-release)

**Use for**: Release notes and documentation

```
/document-release
Version: "1.0.0"

Output:
- Release notes
- Changelog
- Migration guide
- API documentation
```

---

## Workflow: Building Your AI SEO Platform with GStack

### Phase 1: Planning (Week 1)

```
1. /office-hours
   Describe: "AI SEO Agent SaaS Platform"
   
2. /plan-ceo-review
   Feature: "Multi-dimensional SEO optimization"
   
3. /plan-eng-review
   Feature: "AI agent orchestration system"
   
4. /plan-design-review
   Feature: "Real-time monitoring dashboard"
```

### Phase 2: Development (Weeks 2-8)

```
For each feature:

1. Create feature branch
   git checkout -b feature/name

2. /plan-eng-review
   Get architecture recommendations

3. /design-consultation
   Get design recommendations

4. Implement feature

5. /review
   Get code review

6. /qa
   Run QA tests

7. /ship
   Create and merge PR
```

### Phase 3: Deployment (Weeks 9-12)

```
1. /land-and-deploy
   Deploy to staging

2. /qa
   Full QA testing

3. /canary
   Canary deployment to production

4. /document-release
   Create release notes

5. /ship
   Final production deployment
```

---

## GStack Skills Mapped to Your Requirements

### Requirement 1: User Goal Configuration
```
/design-consultation → UI/UX for goal creation
/plan-eng-review → Database schema design
/review → Code review for goal management
```

### Requirement 2: AI Agent Orchestration
```
/plan-eng-review → Agent architecture
/cso → Security review of agent execution
/review → Code review for agent system
```

### Requirement 3: Multi-Dimensional SEO Optimization
```
/plan-eng-review → Optimization algorithm design
/benchmark → Performance testing
/review → Code review for optimization
```

### Requirement 4: Organic Traffic Tracking
```
/design-consultation → Dashboard design
/plan-eng-review → Data pipeline design
/review → Code review for tracking
```

### Requirement 5: AI Visibility Amplification
```
/plan-eng-review → AI visibility tracking design
/review → Code review for tracking
/qa → Testing AI visibility features
```

### Requirement 6: Strategy Execution and Reporting
```
/design-consultation → Report design
/plan-eng-review → Report generation system
/review → Code review for reporting
```

### Requirement 7: Real-Time Monitoring and Alerts
```
/design-consultation → Dashboard design
/plan-eng-review → Real-time system design
/benchmark → Performance testing
/review → Code review for monitoring
```

### Requirement 8: Multi-Location and Multi-Keyword Support
```
/plan-eng-review → Multi-dimensional data model
/review → Code review for multi-support
/qa → Testing multi-location/keyword features
```

### Requirement 9: Data Persistence and Reliability
```
/cso → Security review of data storage
/plan-eng-review → Database design
/review → Code review for persistence
```

### Requirement 10: User Authentication and Authorization
```
/cso → Security review of auth system
/plan-eng-review → Auth architecture
/review → Code review for auth
```

---

## GStack Configuration for Your Project

### Create `.claude/skills/gstack/config.md`

```markdown
# AI SEO Agent SaaS Platform - GStack Config

## Project Info
- Name: AI SEO Agent SaaS
- Type: SaaS Platform
- Tech Stack: Python FastAPI, React, PostgreSQL, Redis
- Infrastructure: Neon DB, Cloudflare R2, Railway, Vercel

## Team Roles (Simulated by GStack)
- CEO: Product vision and prioritization
- CTO: Architecture and technical decisions
- Design Lead: UI/UX and component design
- QA Lead: Testing and quality assurance
- Security Officer: Security and compliance
- Release Manager: Deployment and releases
- Doc Engineer: Documentation

## Key Metrics
- Logical lines of code per day: Target 810× improvement
- Deployment frequency: Daily
- Code review time: < 30 minutes
- QA cycle time: < 1 hour
- Security audit frequency: Weekly

## Deployment Strategy
- Staging: Railway
- Production: Railway + Vercel (frontend)
- Database: Neon DB
- Storage: Cloudflare R2
- Monitoring: Datadog

## Security Requirements
- OWASP Top 10 compliance
- STRIDE threat modeling
- SOC 2 Type II ready
- GDPR/CCPA compliant
```

---

## Advanced: GStack + Your AI Agents

### Integration Pattern

```
Your AI Agents
    ↓
GStack Skills
    ├─→ /plan-eng-review (Architecture)
    ├─→ /review (Code quality)
    ├─→ /qa (Testing)
    ├─→ /cso (Security)
    └─→ /ship (Deployment)
    ↓
Production
```

### Example: Building SEO Optimization Agent

```
1. /office-hours
   "Building an AI agent that optimizes websites for SEO"

2. /plan-ceo-review
   "What's the MVP for this agent?"

3. /plan-eng-review
   "How should we architect the agent system?"

4. /design-consultation
   "How should users interact with the agent?"

5. Implement agent code

6. /review
   "Review the agent implementation"

7. /qa
   "Test the agent on staging"

8. /cso
   "Security review of agent execution"

9. /ship
   "Deploy agent to production"
```

---

## GStack Commands Reference

### Planning Commands
```
/office-hours          - Describe your product
/plan-ceo-review       - CEO perspective on feature
/plan-eng-review       - Engineering perspective
/plan-design-review    - Design perspective
/autoplan              - Auto-generate plan
```

### Design Commands
```
/design-consultation   - Get design feedback
/design-shotgun        - Rapid design iteration
/design-html           - Generate HTML/CSS
/design-review         - Review design
```

### Development Commands
```
/review                - Code review
/investigate           - Investigate issues
/codex                 - Code exploration
/benchmark             - Performance testing
```

### Testing Commands
```
/qa                    - Full QA testing
/qa-only               - QA testing only
/browse                - Web browsing
/connect-chrome        - Connect to Chrome
```

### Deployment Commands
```
/ship                  - Ship a PR
/land-and-deploy       - Land and deploy
/canary                - Canary deployment
/setup-deploy          - Setup deployment
```

### Security Commands
```
/cso                   - Chief Security Officer
/setup-browser-cookies - Setup cookies
```

### Documentation Commands
```
/document-release      - Document release
/retro                 - Retrospective
```

### Utility Commands
```
/setup                 - Setup GStack
/setup-gbrain          - Setup GBrain
/setup-browser-cookies - Setup cookies
```

---

## Best Practices

### 1. Use /office-hours First
Always start with `/office-hours` to align on product vision.

### 2. Plan Before Building
Use `/plan-*-review` commands before implementing features.

### 3. Review Every PR
Use `/review` on every branch before merging.

### 4. QA Before Shipping
Use `/qa` on staging before production deployment.

### 5. Security First
Use `/cso` for security-sensitive features.

### 6. Document Releases
Use `/document-release` for every production release.

---

## Troubleshooting

### GStack Skills Not Available

```bash
# Reinstall GStack
rm -rf ~/.claude/skills/gstack
git clone --single-branch --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack
cd ~/.claude/skills/gstack
./setup
```

### Skills Not Showing in Claude Code

```
1. Restart Claude Code
2. Check ~/.claude/skills/gstack exists
3. Verify CLAUDE.md has gstack section
4. Run /setup command
```

### QA Tests Failing

```
1. Check staging URL is accessible
2. Verify browser is connected (/connect-chrome)
3. Run /qa-only for debugging
4. Check browser cookies (/setup-browser-cookies)
```

---

## Integration with Your Tech Stack

### Python FastAPI + GStack

```python
# Use /review for code review
# Use /cso for security audit
# Use /benchmark for performance testing

# Example: Agent implementation
class SEOAgent:
    async def optimize(self, goal: SEOGoal):
        # GStack will review this code
        # GStack will test this code
        # GStack will audit this code
        pass
```

### React + GStack

```typescript
// Use /design-consultation for UI design
// Use /design-html for component generation
// Use /review for code review

// Example: Dashboard component
export function Dashboard() {
  // GStack will review this component
  // GStack will test this component
  // GStack will audit accessibility
}
```

### Database + GStack

```sql
-- Use /plan-eng-review for schema design
-- Use /cso for security review
-- Use /review for SQL review

-- Example: Schema
CREATE TABLE seo_goals (
  -- GStack will review this schema
  -- GStack will audit security
);
```

---

## Metrics: GStack Impact on Your Project

### Expected Improvements

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Code Review Time | 2 hours | 15 minutes | 8× faster |
| QA Cycle Time | 4 hours | 30 minutes | 8× faster |
| Security Audit Time | 1 day | 1 hour | 24× faster |
| Deployment Time | 2 hours | 15 minutes | 8× faster |
| Documentation Time | 4 hours | 30 minutes | 8× faster |
| **Total Cycle Time** | **13 hours** | **2 hours** | **6.5× faster** |

### Productivity Gains

- Garry Tan's 2026 productivity: **810× his 2013 pace**
- Your expected improvement: **6-8× faster development**
- Time to MVP: **4-6 weeks** (vs 12-16 weeks traditional)

---

## Next Steps

1. ✓ Install GStack
2. ✓ Configure Claude Code
3. ✓ Run /office-hours for your project
4. ✓ Use /plan-ceo-review for features
5. ✓ Use /plan-eng-review for architecture
6. ✓ Use /review for code review
7. ✓ Use /qa for testing
8. ✓ Use /ship for deployment
9. ✓ Use /cso for security
10. ✓ Use /document-release for releases

---

## Resources

- **GStack GitHub**: https://github.com/garrytan/gstack
- **GStack Documentation**: https://github.com/garrytan/gstack/blob/main/SKILL.md
- **GBrain (Agent Brain)**: https://github.com/garrytan/gbrain
- **Garry Tan's Blog**: https://x.com/garrytan

---

## Conclusion

GStack transforms your development workflow by providing:

✓ **23 specialized AI skills** for every role
✓ **Automated code review** and QA
✓ **Security audits** built-in
✓ **Release automation** for fast deployments
✓ **6-8× faster development** cycle
✓ **Production-ready** from day one

With GStack, you can build your AI SEO platform **6-8× faster** than traditional development, with better code quality, security, and documentation.

**Start with `/office-hours` and watch your productivity soar!**
