"""Prompt Engineering Framework for SEO Tasks."""
import logging
from typing import Optional, Dict, Any, List
from enum import Enum

logger = logging.getLogger(__name__)


class PromptTemplate(str, Enum):
    """SEO-specific prompt templates."""
    
    # Content Generation
    BLOG_POST_GENERATION = "blog_post_generation"
    CONTENT_OPTIMIZATION = "content_optimization"
    META_DESCRIPTION = "meta_description"
    TITLE_TAG = "title_tag"
    
    # Link Building
    OUTREACH_MESSAGE = "outreach_message"
    GUEST_POST_PITCH = "guest_post_pitch"
    BROKEN_LINK_EMAIL = "broken_link_email"
    
    # Analysis
    KEYWORD_ANALYSIS = "keyword_analysis"
    COMPETITOR_ANALYSIS = "competitor_analysis"
    CONTENT_GAP_ANALYSIS = "content_gap_analysis"
    
    # Recommendations
    SEO_RECOMMENDATIONS = "seo_recommendations"
    OPTIMIZATION_STRATEGY = "optimization_strategy"
    BRAND_VOICE_ANALYSIS = "brand_voice_analysis"


class PromptEngine:
    """Manages prompt engineering for SEO tasks."""

    # System prompts for different contexts
    SYSTEM_PROMPTS = {
        "seo_expert": """You are an expert SEO specialist with 10+ years of experience in search engine optimization. 
You understand Google's ranking factors, content strategy, technical SEO, and link building best practices.
Provide actionable, data-driven recommendations that are specific and implementable.
Always consider user intent, search volume, and keyword difficulty in your recommendations.""",

        "content_writer": """You are a professional content writer specializing in SEO-optimized content.
You write engaging, informative content that ranks well in search engines while maintaining readability and user engagement.
Your content is well-structured with proper headings, bullet points, and internal linking suggestions.
You maintain a professional yet conversational tone.""",

        "link_builder": """You are an expert in link building and outreach strategy.
You understand what makes a high-quality backlink and how to craft compelling outreach messages.
Your outreach emails are personalized, concise, and focused on mutual benefit.
You know how to identify relevant link opportunities and approach them professionally.""",
    }

    # Prompt templates for common SEO tasks
    TEMPLATES = {
        PromptTemplate.BLOG_POST_GENERATION: """Generate a comprehensive blog post about "{topic}" targeting the keyword "{keyword}".

Requirements:
- Target keyword density: 1-2%
- Include an engaging introduction that addresses user intent
- Structure with clear H2 and H3 headings
- Include at least 3 practical examples or case studies
- Add a strong call-to-action at the end
- Suggest 3-5 internal linking opportunities
- Estimated word count: {word_count} words

Format the response as:
1. Title (SEO-optimized)
2. Meta description (160 characters max)
3. Blog post content with markdown formatting
4. Internal linking suggestions""",

        PromptTemplate.CONTENT_OPTIMIZATION: """Analyze and optimize the following content for SEO:

Current Content:
{content}

Target Keywords: {keywords}
Current Ranking Position: {ranking_position}

Provide specific recommendations for:
1. Keyword optimization and placement
2. Heading structure improvements
3. Content gaps to fill
4. Internal linking opportunities
5. Meta tag optimization
6. Readability improvements

Format as a structured list with specific, actionable recommendations.""",

        PromptTemplate.META_DESCRIPTION: """Create an SEO-optimized meta description for:

Title: {title}
Content Summary: {summary}
Target Keywords: {keywords}

Requirements:
- Exactly 155-160 characters
- Include primary keyword naturally
- Include a compelling call-to-action
- Avoid keyword stuffing
- Make it click-worthy

Provide 3 variations.""",

        PromptTemplate.TITLE_TAG: """Create SEO-optimized title tags for:

Topic: {topic}
Target Keywords: {keywords}
Current Ranking: {ranking}

Requirements:
- 50-60 characters
- Include primary keyword at the beginning
- Include power words or numbers if relevant
- Avoid keyword stuffing
- Make it compelling and click-worthy

Provide 5 variations ranked by effectiveness.""",

        PromptTemplate.OUTREACH_MESSAGE: """Create a personalized outreach email for link building:

Target Website: {target_website}
Target Website Topic: {target_topic}
Our Website: {our_website}
Our Content: {our_content}
Link Anchor Text: {anchor_text}

Requirements:
- Keep it under 150 words
- Personalize with specific details about their site
- Explain mutual benefit
- Include a clear call-to-action
- Professional but friendly tone
- No aggressive sales language

Provide the email body (without subject line).""",

        PromptTemplate.GUEST_POST_PITCH: """Create a guest post pitch email:

Target Publication: {publication}
Publication Audience: {audience}
Proposed Topic: {topic}
Our Expertise: {expertise}

Requirements:
- Keep it under 200 words
- Show familiarity with their content
- Explain why this topic fits their audience
- Highlight our unique angle
- Include 2-3 alternative topic ideas
- Professional tone with personality

Provide the complete pitch email.""",

        PromptTemplate.KEYWORD_ANALYSIS: """Analyze the following keywords for SEO opportunity:

Keywords: {keywords}
Current Rankings: {rankings}
Target Industry: {industry}

Provide analysis for each keyword:
1. Search intent classification (informational/navigational/commercial/transactional)
2. Estimated search volume trend
3. Keyword difficulty assessment
4. Recommended content type
5. Related long-tail variations
6. Competitive landscape overview

Format as a structured table.""",

        PromptTemplate.COMPETITOR_ANALYSIS: """Analyze our competitor's SEO strategy:

Competitor Website: {competitor_url}
Our Website: {our_url}
Target Keywords: {keywords}

Analyze:
1. Their top-ranking keywords
2. Content strategy and gaps
3. Backlink profile strengths
4. Technical SEO implementation
5. Content quality and depth
6. Opportunities we can exploit

Provide actionable recommendations for our strategy.""",

        PromptTemplate.SEO_RECOMMENDATIONS: """Based on the following SEO audit data, provide recommendations:

Current Rankings: {rankings}
Traffic Data: {traffic_data}
Technical Issues: {technical_issues}
Content Gaps: {content_gaps}

Prioritize recommendations by:
1. Impact potential (high/medium/low)
2. Implementation difficulty (easy/medium/hard)
3. Timeline to results (quick/medium/long-term)

Provide top 10 actionable recommendations.""",

        PromptTemplate.BRAND_VOICE_ANALYSIS: """Analyze the brand voice from the following content samples:

Content Samples:
{content_samples}

Identify and describe:
1. Tone (formal/casual/professional/friendly/etc.)
2. Vocabulary level and terminology preferences
3. Sentence structure patterns
4. Common phrases or expressions
5. Unique brand characteristics
6. Target audience perception

Provide guidelines for maintaining this voice in future content.""",
    }

    @staticmethod
    def get_system_prompt(context: str = "seo_expert") -> str:
        """Get system prompt for a context.
        
        Args:
            context: Context type (seo_expert, content_writer, link_builder)
            
        Returns:
            System prompt string
        """
        return PromptEngine.SYSTEM_PROMPTS.get(
            context,
            PromptEngine.SYSTEM_PROMPTS["seo_expert"]
        )

    @staticmethod
    def generate_prompt(
        template: PromptTemplate,
        **variables
    ) -> str:
        """Generate a prompt from a template.
        
        Args:
            template: Prompt template to use
            **variables: Variables to fill in the template
            
        Returns:
            Generated prompt string
        """
        if template not in PromptEngine.TEMPLATES:
            logger.warning(f"Unknown template: {template}")
            return ""

        template_str = PromptEngine.TEMPLATES[template]
        try:
            return template_str.format(**variables)
        except KeyError as e:
            logger.error(f"Missing variable in template: {str(e)}")
            raise

    @staticmethod
    def compose_prompts(prompts: List[str], separator: str = "\n\n") -> str:
        """Compose multiple prompts into one.
        
        Args:
            prompts: List of prompts to compose
            separator: Separator between prompts
            
        Returns:
            Composed prompt
        """
        return separator.join(prompts)

    @staticmethod
    def add_context(prompt: str, context: Dict[str, Any]) -> str:
        """Add context information to a prompt.
        
        Args:
            prompt: Original prompt
            context: Context dictionary
            
        Returns:
            Prompt with added context
        """
        context_str = "\n\nContext Information:\n"
        for key, value in context.items():
            context_str += f"- {key}: {value}\n"

        return prompt + context_str

    @staticmethod
    def add_constraints(prompt: str, constraints: List[str]) -> str:
        """Add constraints to a prompt.
        
        Args:
            prompt: Original prompt
            constraints: List of constraints
            
        Returns:
            Prompt with added constraints
        """
        constraints_str = "\n\nConstraints:\n"
        for i, constraint in enumerate(constraints, 1):
            constraints_str += f"{i}. {constraint}\n"

        return prompt + constraints_str

    @staticmethod
    def add_examples(prompt: str, examples: List[Dict[str, str]]) -> str:
        """Add examples to a prompt.
        
        Args:
            prompt: Original prompt
            examples: List of example dictionaries with 'input' and 'output' keys
            
        Returns:
            Prompt with added examples
        """
        examples_str = "\n\nExamples:\n"
        for i, example in enumerate(examples, 1):
            examples_str += f"\nExample {i}:\n"
            examples_str += f"Input: {example.get('input', '')}\n"
            examples_str += f"Output: {example.get('output', '')}\n"

        return prompt + examples_str

    @staticmethod
    def create_chain_prompt(
        main_prompt: str,
        follow_up_prompts: List[str]
    ) -> List[str]:
        """Create a chain of prompts for multi-step reasoning.
        
        Args:
            main_prompt: Main prompt
            follow_up_prompts: List of follow-up prompts
            
        Returns:
            List of prompts in sequence
        """
        return [main_prompt] + follow_up_prompts
