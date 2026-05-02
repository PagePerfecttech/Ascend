# Keyword Research Module Documentation

## Overview

The Keyword Research Module is a comprehensive keyword research engine that provides:

- **Keyword Discovery**: Discover related keywords from seed keywords using multiple APIs
- **Difficulty Calculation**: Calculate keyword difficulty scores using API data and estimation
- **Keyword Clustering**: Cluster keywords by semantic similarity, search volume, or search intent
- **Long-Tail Identification**: Identify long-tail keyword opportunities
- **Question Keyword Identification**: Find question-based keywords for featured snippets
- **Trend Analysis**: Analyze keyword trends and forecast future search volumes
- **Keyword Gap Analysis**: Identify keyword gaps between target and competitor domains

## Architecture

### Components

1. **API Integrations** (`api_integrations.py`)
   - SEMrush Integration
   - Ahrefs Integration
   - Moz Integration
   - Aggregation Manager

2. **Keyword Discovery** (`keyword_discovery.py`)
   - Discover related keywords from seed keywords
   - Expand keyword clusters with multiple levels

3. **Difficulty Calculator** (`difficulty_calculator.py`)
   - Calculate keyword difficulty from APIs
   - Estimate difficulty based on keyword characteristics
   - Batch processing for multiple keywords

4. **Keyword Clustering** (`keyword_clustering.py`)
   - Semantic similarity clustering
   - Search volume-based clustering
   - Search intent-based clustering
   - Topic mapping

5. **Long-Tail Identifier** (`long_tail_identifier.py`)
   - Identify long-tail keywords
   - Calculate long-tail potential
   - Rank by opportunity

6. **Question Identifier** (`question_identifier.py`)
   - Identify question-based keywords
   - Calculate featured snippet potential
   - Generate content suggestions

7. **Trend Analyzer** (`trend_analyzer.py`)
   - Analyze keyword trends
   - Identify emerging keywords
   - Forecast future volumes
   - Analyze seasonality

8. **Gap Analyzer** (`gap_analyzer.py`)
   - Analyze keyword gaps between domains
   - Find quick-win keywords
   - Find strategic keywords
   - Multi-competitor analysis

9. **Main Service** (`keyword_research_service.py`)
   - Orchestrates all components
   - Conducts comprehensive research
   - Generates recommendations

## API Endpoints

### Comprehensive Keyword Research
```
POST /api/v1/keyword-research/research
```

Request:
```json
{
  "seed_keywords": ["seo", "digital marketing"],
  "target_domain": "example.com",
  "include_long_tail": true,
  "include_questions": true,
  "include_clustering": true,
  "include_trends": true,
  "include_gap_analysis": false,
  "max_keywords": 100
}
```

Response:
```json
{
  "seed_keywords": ["seo"],
  "discovered_keywords": [...],
  "long_tail_keywords": [...],
  "question_keywords": [...],
  "keyword_clusters": [...],
  "trends": {...},
  "gap_analysis": null,
  "total_keywords_discovered": 50,
  "opportunity_score": 75.5,
  "recommendations": [...]
}
```

### Keyword Difficulty
```
POST /api/v1/keyword-research/difficulty
```

Request:
```json
{
  "keywords": ["seo", "seo tools", "best seo tools"]
}
```

Response:
```json
{
  "keywords": {
    "seo": 75.0,
    "seo tools": 55.0,
    "best seo tools": 30.0
  },
  "average_difficulty": 53.3
}
```

### Keyword Clustering
```
POST /api/v1/keyword-research/clustering
```

Request:
```json
{
  "keywords": ["seo", "seo tools", "marketing", "digital marketing"],
  "clustering_method": "semantic"
}
```

Response:
```json
{
  "clusters": [
    {
      "cluster_id": "cluster_0",
      "cluster_name": "seo",
      "keywords": ["seo", "seo tools"],
      "primary_keyword": "seo",
      "search_intent": "informational",
      "average_difficulty": 65.0,
      "average_search_volume": 3000,
      "cluster_size": 2
    }
  ],
  "cluster_count": 2
}
```

### Keyword Gap Analysis
```
POST /api/v1/keyword-research/gap-analysis
```

Request:
```json
{
  "target_keywords": ["seo", "seo tools"],
  "competitor_keywords": ["seo", "seo tools", "seo software", "seo services"]
}
```

Response:
```json
{
  "target_keywords_count": 2,
  "competitor_keywords_count": 4,
  "gap_keywords_count": 2,
  "gap_percentage": 50.0,
  "opportunity_score": 65.0,
  "total_gap_search_volume": 5000,
  "average_gap_difficulty": 35.0,
  "gap_keywords": [...]
}
```

### Keyword Metrics
```
POST /api/v1/keyword-research/metrics
```

Request:
```json
{
  "keyword": "seo"
}
```

Response:
```json
{
  "keyword": "seo",
  "search_volume": 5000,
  "keyword_difficulty": 75.0,
  "cpc": 2.50,
  "is_long_tail": false,
  "is_question_keyword": false,
  "featured_snippet_potential": 0.0,
  "api_sources": ["semrush", "ahrefs"]
}
```

### Long-Tail Keywords
```
GET /api/v1/keyword-research/long-tail/{keyword}?limit=20
```

Response:
```json
{
  "seed_keyword": "seo",
  "long_tail_keywords": [...],
  "count": 15
}
```

### Question Keywords
```
GET /api/v1/keyword-research/questions/{keyword}?limit=20
```

Response:
```json
{
  "seed_keyword": "seo",
  "question_keywords": [...],
  "count": 12
}
```

## Configuration

### Environment Variables

```bash
# SEMrush API
SEMRUSH_API_KEY=your_semrush_api_key

# Ahrefs API
AHREFS_API_KEY=your_ahrefs_api_key

# Moz API
MOZ_API_KEY=your_moz_api_key
```

## Usage Examples

### Basic Keyword Research

```python
from app.services.keyword_research import KeywordResearchService

service = KeywordResearchService()

# Conduct comprehensive research
result = await service.conduct_comprehensive_research(
    seed_keywords=["seo", "digital marketing"],
    include_long_tail=True,
    include_questions=True,
    include_clustering=True,
    max_keywords=100
)

print(f"Discovered {result['total_keywords_discovered']} keywords")
print(f"Opportunity score: {result['opportunity_score']}")
print(f"Recommendations: {result['recommendations']}")
```

### Keyword Difficulty Analysis

```python
from app.services.keyword_research import KeywordDifficultyCalculator

calculator = KeywordDifficultyCalculator()

# Calculate difficulty for multiple keywords
difficulties = await calculator.calculate_difficulties_batch([
    "seo",
    "seo tools",
    "best seo tools for beginners"
])

for keyword, difficulty in difficulties.items():
    print(f"{keyword}: {difficulty:.1f}")
```

### Keyword Clustering

```python
from app.services.keyword_research import KeywordClusteringEngine

clustering = KeywordClusteringEngine()

# Cluster by semantic similarity
clusters = clustering.cluster_by_semantic_similarity([
    "seo",
    "seo tools",
    "seo software",
    "marketing",
    "digital marketing"
])

for cluster in clusters:
    print(f"Cluster: {cluster['primary_keyword']}")
    print(f"Keywords: {cluster['keywords']}")
```

### Long-Tail Keyword Identification

```python
from app.services.keyword_research import LongTailKeywordIdentifier

identifier = LongTailKeywordIdentifier()

# Identify long-tail keywords
keywords = [
    {"keyword": "seo", "search_volume": 5000, "keyword_difficulty": 75},
    {"keyword": "best seo tools", "search_volume": 500, "keyword_difficulty": 25},
    {"keyword": "seo for beginners", "search_volume": 800, "keyword_difficulty": 30},
]

long_tail = identifier.identify_long_tail_keywords(keywords)
print(f"Found {len(long_tail)} long-tail keywords")
```

### Question Keyword Identification

```python
from app.services.keyword_research import QuestionKeywordIdentifier

identifier = QuestionKeywordIdentifier()

# Identify question keywords
keywords = [
    {"keyword": "how to do seo", "search_volume": 1000, "keyword_difficulty": 30},
    {"keyword": "what is seo", "search_volume": 2000, "keyword_difficulty": 25},
    {"keyword": "seo tools", "search_volume": 3000, "keyword_difficulty": 50},
]

questions = identifier.identify_question_keywords(keywords)
print(f"Found {len(questions)} question keywords")

# Get featured snippet opportunities
opportunities = identifier.get_featured_snippet_opportunities(keywords, limit=10)
```

### Keyword Gap Analysis

```python
from app.services.keyword_research import KeywordGapAnalyzer

analyzer = KeywordGapAnalyzer()

# Analyze gaps
target_keywords = [
    {"keyword": "seo"},
    {"keyword": "seo tools"}
]

competitor_keywords = [
    {"keyword": "seo", "search_volume": 5000, "keyword_difficulty": 75},
    {"keyword": "seo tools", "search_volume": 2000, "keyword_difficulty": 55},
    {"keyword": "seo software", "search_volume": 1500, "keyword_difficulty": 45},
    {"keyword": "seo services", "search_volume": 1000, "keyword_difficulty": 40},
]

gap_analysis = analyzer.analyze_keyword_gap(target_keywords, competitor_keywords)
print(f"Gap keywords: {gap_analysis['gap_keywords_count']}")
print(f"Opportunity score: {gap_analysis['opportunity_score']}")

# Find quick wins
quick_wins = analyzer.find_quick_win_keywords(
    target_keywords,
    competitor_keywords,
    difficulty_threshold=40,
    volume_threshold=100
)
print(f"Quick win keywords: {len(quick_wins)}")
```

### Trend Analysis

```python
from app.services.keyword_research import KeywordTrendAnalyzer

analyzer = KeywordTrendAnalyzer()

# Analyze trends
historical_data = [
    {"date": "2024-01-01", "search_volume": 1000},
    {"date": "2024-02-01", "search_volume": 1500},
    {"date": "2024-03-01", "search_volume": 2000},
]

trend = analyzer.analyze_trend("seo", historical_data)
print(f"Trend direction: {trend['trend_direction']}")
print(f"Trend percentage: {trend['trend_percentage']:.1f}%")

# Forecast future volumes
forecasts = analyzer.forecast_keyword_volume("seo", historical_data, periods=3)
for forecast in forecasts:
    print(f"{forecast['date']}: {forecast['forecasted_volume']} (confidence: {forecast['confidence']})")
```

## Testing

### Unit Tests

```bash
pytest backend/tests/unit/test_keyword_research.py -v
```

### Integration Tests

```bash
pytest backend/tests/integration/test_keyword_research_endpoints.py -v
```

### Test Coverage

```bash
pytest backend/tests/unit/test_keyword_research.py --cov=app.services.keyword_research
```

## Performance Considerations

1. **API Rate Limiting**: The module respects API rate limits from SEMrush, Ahrefs, and Moz
2. **Caching**: Consider implementing caching for frequently requested keywords
3. **Batch Processing**: Use batch endpoints when available for better performance
4. **Async Operations**: All API calls are async for better concurrency

## Error Handling

The module includes comprehensive error handling:

- API failures are logged and gracefully handled
- Fallback to estimation when APIs are unavailable
- Retry logic with exponential backoff
- Detailed error messages for debugging

## Future Enhancements

1. **Machine Learning Models**: Implement ML models for better difficulty prediction
2. **Advanced Clustering**: Add more sophisticated clustering algorithms
3. **Real-time Monitoring**: Monitor keyword trends in real-time
4. **Competitor Tracking**: Track competitor keyword changes
5. **Content Recommendations**: Generate content recommendations based on keywords
6. **Multi-language Support**: Support keyword research in multiple languages

## Troubleshooting

### API Keys Not Working

Ensure environment variables are set correctly:
```bash
export SEMRUSH_API_KEY=your_key
export AHREFS_API_KEY=your_key
export MOZ_API_KEY=your_key
```

### No Keywords Discovered

- Check seed keywords are valid
- Verify API keys are configured
- Check API rate limits haven't been exceeded

### Slow Performance

- Reduce `max_keywords` parameter
- Use specific clustering methods instead of all
- Consider caching results

## Support

For issues or questions, please refer to the main project documentation or contact the development team.
