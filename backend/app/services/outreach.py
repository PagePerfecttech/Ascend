"""Outreach message generation service for link building."""

import logging
from typing import Optional, Dict, Any
from uuid import UUID

from app.core.config import settings

logger = logging.getLogger(__name__)


class OutreachService:
    """Service for generating personalized outreach messages."""

    def __init__(self):
        """Initialize outreach service."""
        self.templates = self._load_templates()

    def _load_templates(self) -> Dict[str, str]:
        """Load outreach message templates.
        
        Returns:
            Dictionary of templates
        """
        return {
            "generic": """Hi {contact_name},

I came across your article on {article_title} and found it really valuable. 

I recently published a comprehensive guide on {topic} that complements your content perfectly. I think your readers would find it useful.

Would you be open to linking to it? Here's the link: {link_url}

Looking forward to hearing from you!

Best regards,
{sender_name}""",

            "resource": """Hi {contact_name},

I've been following your work on {topic} and I'm impressed with the quality of your content.

I've compiled a comprehensive resource on {topic} that I think would be a great addition to your {article_title} article. It covers {key_points}.

Would you consider linking to it? {link_url}

Thanks!

{sender_name}""",

            "broken_link": """Hi {contact_name},

I noticed that your article on {article_title} has a broken link to {broken_url}.

I have a great resource that covers the same topic: {link_url}

Would you be interested in updating the link? It would provide better value to your readers.

Thanks!

{sender_name}""",

            "collaboration": """Hi {contact_name},

I'm a big fan of your content on {topic}. I think we could create something amazing together.

I'd love to collaborate on a guest post or co-create a resource about {topic}. I believe our combined expertise would provide tremendous value.

Would you be interested in discussing this further?

Best regards,
{sender_name}""",

            "mention": """Hi {contact_name},

I recently mentioned your work in my article on {topic}: {link_url}

I thought you'd appreciate knowing that your insights are being referenced. Feel free to share it with your audience if you find it valuable!

Best regards,
{sender_name}""",
        }

    def generate_outreach_message(
        self,
        template_type: str = "generic",
        contact_name: Optional[str] = None,
        article_title: Optional[str] = None,
        topic: Optional[str] = None,
        link_url: Optional[str] = None,
        sender_name: Optional[str] = None,
        key_points: Optional[str] = None,
        broken_url: Optional[str] = None,
    ) -> str:
        """Generate a personalized outreach message.
        
        Args:
            template_type: Type of template to use
            contact_name: Name of contact person
            article_title: Title of article being referenced
            topic: Topic of the content
            link_url: URL to link to
            sender_name: Name of sender
            key_points: Key points covered
            broken_url: URL of broken link (for broken link template)
            
        Returns:
            Generated outreach message
        """
        if template_type not in self.templates:
            logger.warning(f"Unknown template type: {template_type}, using generic")
            template_type = "generic"

        template = self.templates[template_type]

        # Prepare variables
        variables = {
            "contact_name": contact_name or "there",
            "article_title": article_title or "your article",
            "topic": topic or "this topic",
            "link_url": link_url or "https://example.com",
            "sender_name": sender_name or "Best regards",
            "key_points": key_points or "important insights",
            "broken_url": broken_url or "the resource",
        }

        # Generate message
        try:
            message = template.format(**variables)
            logger.info(f"Generated {template_type} outreach message")
            return message
        except KeyError as e:
            logger.error(f"Missing variable in template: {e}")
            return template

    def generate_bulk_outreach_messages(
        self,
        opportunities: list,
        template_type: str = "generic",
        sender_name: Optional[str] = None,
    ) -> Dict[str, str]:
        """Generate outreach messages for multiple opportunities.
        
        Args:
            opportunities: List of opportunity dictionaries
            template_type: Type of template to use
            sender_name: Name of sender
            
        Returns:
            Dictionary mapping opportunity ID to message
        """
        messages = {}

        for opp in opportunities:
            message = self.generate_outreach_message(
                template_type=template_type,
                contact_name=opp.get("contact_name"),
                article_title=opp.get("article_title"),
                topic=opp.get("topic"),
                link_url=opp.get("link_url"),
                sender_name=sender_name,
                key_points=opp.get("key_points"),
                broken_url=opp.get("broken_url"),
            )
            messages[str(opp.get("id", "unknown"))] = message

        logger.info(f"Generated {len(messages)} outreach messages")
        return messages

    def personalize_message(
        self,
        message: str,
        contact_info: Dict[str, Any],
    ) -> str:
        """Personalize a message with contact information.
        
        Args:
            message: Base message
            contact_info: Contact information dictionary
            
        Returns:
            Personalized message
        """
        personalized = message

        # Add personalization based on contact info
        if contact_info.get("recent_article"):
            personalized += f"\n\nP.S. I really enjoyed your recent article on {contact_info['recent_article']}!"

        if contact_info.get("shared_interest"):
            personalized += f"\n\nWe both seem to be passionate about {contact_info['shared_interest']}."

        return personalized

    def get_template_list(self) -> Dict[str, str]:
        """Get list of available templates.
        
        Returns:
            Dictionary of template names and descriptions
        """
        descriptions = {
            "generic": "General outreach message for link requests",
            "resource": "Message highlighting a complementary resource",
            "broken_link": "Message offering to fix a broken link",
            "collaboration": "Message proposing collaboration",
            "mention": "Message notifying about a mention",
        }
        return descriptions

    def validate_message(self, message: str) -> Dict[str, Any]:
        """Validate an outreach message.
        
        Args:
            message: Message to validate
            
        Returns:
            Validation results
        """
        validation = {
            "is_valid": True,
            "issues": [],
            "suggestions": [],
            "length": len(message),
            "word_count": len(message.split()),
        }

        # Check length
        if len(message) < 100:
            validation["issues"].append("Message is too short (minimum 100 characters)")
            validation["is_valid"] = False

        if len(message) > 1000:
            validation["suggestions"].append("Consider shortening the message for better engagement")

        # Check for personalization
        if "{" in message or "}" in message:
            validation["issues"].append("Message contains unresolved template variables")
            validation["is_valid"] = False

        # Check for call to action
        if not any(phrase in message.lower() for phrase in ["link", "interested", "consider", "would you"]):
            validation["suggestions"].append("Consider adding a clear call to action")

        # Check for greeting
        if not any(phrase in message.lower() for phrase in ["hi", "hello", "dear"]):
            validation["suggestions"].append("Consider starting with a personalized greeting")

        return validation


# Initialize outreach service
outreach_service = OutreachService()
