# LLM Integration Layer Guide

## Overview

The LLM Integration Layer provides a unified interface for connecting to multiple Large Language Model (LLM) providers, specifically OpenAI and Anthropic Claude. It includes comprehensive features for prompt engineering, token counting, cost tracking, response caching, and automatic fallback mechanisms.

## Architecture

### Components

1. **Base Client** (`base_client.py`)
   - Abstract base class defining the LLM client interface
   - Standardized request/response models
   - Provider and model enumerations

2. **OpenAI Client** (`openai_client.py`)
   - Integration with OpenAI API (GPT-4, GPT-3.5-turbo)
   - Token counting using tiktoken
   - Cost calculation based on OpenAI pricing
   - Streaming support

3. **Claude Client** (`claude_client.py`)
   - Integration with Anthropic Claude API
   - Support for Claude 3 models (Opus, Sonnet, Haiku)
   - Token counting and cost calculation
   - Streaming support

4. **Unified Client** (`unified_client.py`)
   - Unified interface for both providers
   - Automatic fallback mechanism (OpenAI → Claude → Fallback)
   - Cost tracking and threshold management
   - Response caching integration

5. **Prompt Engine** (`prompt_engine.py`)
   - SEO-specific prompt templates
   - System prompts for different contexts
   - Prompt composition and enhancement utilities
   - Support for 10+ SEO tasks

6. **Token Counter** (`token_counter.py`)
   - Token counting utilities
   - Cost estimation across providers
   - Cost tracking and aggregation

7. **Cache Manager** (`cache_manager.py`)
   - Redis-based response caching
   - Local fallback caching
   - Configurable TTLs
   - Cache invalidation strategies

## Supported Models

### OpenAI
- **GPT-4** (8K context)
- **GPT-4 Turbo** (128K context)
- **GPT-3.5 Turbo** (4K context)

### Anthropic Claude
- **Claude 3 Opus** (200K context)
- **Claude 3 Sonnet** (200K context)
- **Claude 3 Haiku** (200K context)

## Configuration

### Environment Variables

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-...

# Anthropic Configuration
ANTHROPIC_API_KEY=sk-ant-...

# LLM Settings
LLM_DEFAULT_MODEL=gpt-4
LLM_FALLBACK_MODELS=["gpt-4", "claude-3-opus-20240229", "gpt-3.5-turbo"]
LLM_CACHE_TTL=86400  # 24 hours
LLM_MAX_TOKENS=4096
LLM_TEMPERATURE=0.7
LLM_COST_THRESHOLD=None  # Optional cost limit per request

# Redis Configuration (for caching)
REDIS_URL=redis://localhost:6379
```

## Usage Examples

### Basic Text Generation

```python
from app.services.llm_service import llm_service

# Generate text
content = await llm_service.generate_content(
    prompt="Write a blog post about SEO best practices",
    model="gpt-4",
    temperature=0.7,
    max_tokens=2000,
    use_cache=True
)
```

### Blog Post Generation

```python
# Generate SEO-optimized blog post
result = await llm_service.generate_blog_post(
    topic="SEO Best Practices",
    keyword="SEO tips",
    word_count=2000,
    model="gpt-4"
)
```

### Content Optimization

```python
# Optimize existing content
recommendations = await llm_service.optimize_content(
    content="Your existing content here...",
    keywords=["keyword1", "keyword2"],
    ranking_position=5,
    model="gpt-4"
)
```

### Outreach Message Generation

```python
# Generate personalized outreach message
message = await llm_service.generate_outreach_message(
    target_website="https://example.com",
    target_topic="Digital Marketing",
    our_website="https://oursite.com",
    our_content="Our comprehensive guide to SEO",
    anchor_text="SEO guide",
    model="gpt-4"
)
```

### Meta Description Generation

```python
# Generate meta descriptions
descriptions = await llm_service.generate_meta_description(
    title="My Blog Post",
    summary="A comprehensive guide to SEO optimization",
    keywords=["SEO", "optimization", "ranking"],
    model="gpt-4"
)
```

### Keyword Analysis

```python
# Analyze keywords
analysis = await llm_service.analyze_keywords(
    keywords=["SEO", "digital marketing", "content strategy"],
    rankings={"SEO": 5, "digital marketing": 12, "content strategy": 8},
    industry="Digital Marketing",
    model="gpt-4"
)
```

### SEO Recommendations

```python
# Get SEO recommendations
recommendations = await llm_service.get_seo_recommendations(
    rankings={"keyword1": 5, "keyword2": 12},
    traffic_data={"organic_traffic": 1000, "growth": 15},
    technical_issues=["slow page speed", "missing meta tags"],
    content_gaps=["missing H1 tags", "poor internal linking"],
    model="gpt-4"
)
```

### Token Counting

```python
# Count tokens
tokens = llm_service.count_tokens(
    "Your text here",
    model="gpt-4"
)
```

### Cost Calculation

```python
# Calculate cost
cost = llm_service.calculate_cost(
    tokens=1000,
    model="gpt-4"
)
```

### Cost Summary

```python
# Get cost tracking summary
summary = llm_service.get_cost_summary()
# Returns: {
#     "total_tokens": 50000,
#     "total_cost": 1.50,
#     "usage_by_model": {...},
#     "usage_count": 25
# }
```

## API Endpoints

### Text Generation
- **POST** `/api/v1/llm/generate` - Generate text
- **POST** `/api/v1/llm/blog-post` - Generate blog post
- **POST** `/api/v1/llm/optimize-content` - Optimize content
- **POST** `/api/v1/llm/outreach-message` - Generate outreach message
- **POST** `/api/v1/llm/meta-descriptions` - Generate meta descriptions

### Analysis
- **POST** `/api/v1/llm/analyze-keywords` - Analyze keywords
- **POST** `/api/v1/llm/seo-recommendations` - Get SEO recommendations

### Utilities
- **POST** `/api/v1/llm/count-tokens` - Count tokens
- **POST** `/api/v1/llm/calculate-cost` - Calculate cost
- **GET** `/api/v1/llm/cost-summary` - Get cost summary
- **POST** `/api/v1/llm/reset-cost-tracking` - Reset cost tracking
- **GET** `/api/v1/llm/available-models` - Get available models

## Prompt Templates

The Prompt Engine includes 10+ SEO-specific templates:

1. **Blog Post Generation** - Generate SEO-optimized blog posts
2. **Content Optimization** - Optimize existing content
3. **Meta Description** - Generate meta descriptions
4. **Title Tag** - Generate title tags
5. **Outreach Message** - Generate link building outreach emails
6. **Guest Post Pitch** - Generate guest post pitches
7. **Keyword Analysis** - Analyze keywords for opportunity
8. **Competitor Analysis** - Analyze competitor strategies
9. **Content Gap Analysis** - Identify content gaps
10. **SEO Recommendations** - Generate SEO recommendations
11. **Brand Voice Analysis** - Analyze and maintain brand voice

## Fallback Mechanism

The unified client implements a sequential fallback strategy:

1. **Primary**: OpenAI GPT-4
2. **Secondary**: Anthropic Claude 3 Opus
3. **Tertiary**: OpenAI GPT-3.5 Turbo
4. **Fallback**: Cached response or error

If the primary model fails, the system automatically tries the next model in the fallback list.

## Caching Strategy

### Cache Keys
Cache keys are generated from:
- User prompt
- Model used
- System prompt (if provided)

### TTLs
- **Content Generation**: 1 hour (3600 seconds)
- **Analysis**: 24 hours (86400 seconds)
- **Recommendations**: 24 hours (86400 seconds)

### Cache Invalidation
- Manual invalidation by prompt/model
- Automatic expiration based on TTL
- Full cache clear option

## Cost Tracking

### Pricing (as of 2024)

**OpenAI:**
- GPT-4: $0.03/1K input, $0.06/1K output
- GPT-4 Turbo: $0.01/1K input, $0.03/1K output
- GPT-3.5 Turbo: $0.0005/1K input, $0.0015/1K output

**Anthropic Claude:**
- Claude 3 Opus: $15/1M input, $75/1M output
- Claude 3 Sonnet: $3/1M input, $15/1M output
- Claude 3 Haiku: $0.25/1M input, $1.25/1M output

### Cost Threshold
Optional cost threshold per request. If exceeded, a warning is logged.

## Error Handling

The LLM layer includes comprehensive error handling:

1. **API Errors**: Caught and logged with fallback attempt
2. **Token Counting Errors**: Fallback to character-based estimation
3. **Cache Errors**: Graceful degradation to direct API call
4. **Provider Unavailability**: Automatic fallback to next provider

## Monitoring and Logging

All LLM operations are logged with:
- Request details (model, tokens, cost)
- Response metadata
- Error information
- Performance metrics

Log level can be configured via `LOG_LEVEL` environment variable.

## Performance Considerations

### Token Counting
- **OpenAI**: Uses tiktoken library (~100ms)
- **Claude**: Character-based estimation (~1ms)

### Response Caching
- **Redis**: <10ms for cache hits
- **Local Cache**: <1ms for cache hits

### API Response Time
- **OpenAI**: 1-5 seconds typical
- **Claude**: 1-5 seconds typical

## Security

### API Key Management
- API keys stored in environment variables
- Never logged or exposed in responses
- Support for secrets manager integration

### Input Validation
- All user inputs validated
- Prompt injection prevention
- Token limit enforcement

### Rate Limiting
- Configurable rate limits per provider
- Automatic retry with exponential backoff
- Cost threshold enforcement

## Testing

Comprehensive test suite included:

```bash
# Run all LLM tests
pytest tests/unit/test_llm_integration.py -v

# Run specific test class
pytest tests/unit/test_llm_integration.py::TestOpenAIClient -v

# Run with coverage
pytest tests/unit/test_llm_integration.py --cov=app.services.llm
```

## Troubleshooting

### Common Issues

1. **API Key Not Found**
   - Ensure `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` is set in `.env`
   - Check that keys are valid and have appropriate permissions

2. **Token Counting Fails**
   - Ensure tiktoken is installed: `pip install tiktoken`
   - System falls back to character-based estimation

3. **Cache Not Working**
   - Ensure Redis is running: `redis-cli ping`
   - Check `REDIS_URL` configuration
   - System falls back to local cache if Redis unavailable

4. **Cost Threshold Exceeded**
   - Check `LLM_COST_THRESHOLD` setting
   - Review cost summary: `GET /api/v1/llm/cost-summary`
   - Reset tracking if needed: `POST /api/v1/llm/reset-cost-tracking`

## Future Enhancements

1. **Additional Providers**
   - Google Gemini
   - Cohere
   - Mistral

2. **Advanced Features**
   - Fine-tuning support
   - Custom model training
   - Batch processing

3. **Optimization**
   - Prompt caching
   - Model selection optimization
   - Cost optimization algorithms

## References

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Anthropic Claude Documentation](https://docs.anthropic.com)
- [tiktoken Documentation](https://github.com/openai/tiktoken)
