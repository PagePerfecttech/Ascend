"""Outreach message generation service for link building campaigns."""

import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class OutreachMessageGenerator:
    """Generates personalized outreach messages for link building campaigns."""

    def __init__(self):
        """Initialize the outreach message generator."""
        self.message_templates = {
            "competitor_backlink": {
                "subject": "Link Opportunity: {domain} Content",
                "body": """Hi {recipient_name},

I came across your article on {source_topic} and found it incredibly valuable. 

I noticed you linked to {competitor_domain} for {topic_area}. We've created a comprehensive resource on {our_topic} that might be an even better fit for your readers.

Would you be open to considering a link to our resource? I believe your audience would find it helpful.

Best regards,
{sender_name}
{sender_company}
{sender_email}""",
            },
            "broken_link": {
                "subject": "Broken Link Fix: {source_topic}",
                "body": """Hi {recipient_name},

I was reading your article on {source_topic} and noticed a broken link in the {section_name} section.

I have a great resource that covers the same topic and would be a perfect replacement. Would you be interested in updating the link?

Here's the resource: {our_url}

Let me know if you'd like more information.

Best regards,
{sender_name}
{sender_company}
{sender_email}""",
            },
            "resource_page": {
                "subject": "Resource Suggestion for {resource_page_topic}",
                "body": """Hi {recipient_name},

I've been following your {resource_page_topic} resource page and think it's fantastic.

We've created a comprehensive guide on {our_topic} that would complement your existing resources perfectly. Would you consider adding it to your collection?

Resource: {our_url}

Looking forward to hearing from you.

Best regards,
{sender_name}
{sender_company}
{sender_email}""",
            },
            "guest_post": {
                "subject": "Guest Post Idea: {topic}",
                "body": """Hi {recipient_name},

I'm a big fan of your blog and the content you publish on {topic}.

I'd love to contribute a guest post on {guest_post_topic}. I believe your audience would find it valuable, and it would provide fresh perspective on the topic.

Here's a brief outline of what I'd propose:
{outline}

Would you be open to discussing this further?

Best regards,
{sender_name}
{sender_company}
{sender_email}""",
            },
            "unlinked_mention": {
                "subject": "Link Addition: {mention_context}",
                "body": """Hi {recipient_name},

I noticed you mentioned {brand_name} in your article on {article_topic}. Thank you for the mention!

I wanted to reach out and see if you'd be open to adding a link to our website. It would help your readers learn more about {topic_area}.

Our URL: {our_url}

Thanks for considering!

Best regards,
{sender_name}
{sender_company}
{sender_email}""",
            },
            "partnership": {
                "subject": "Partnership Opportunity: {partnership_type}",
                "body": """Hi {recipient_name},

I've been impressed with your work in the {industry} space and think there could be great synergy between our organizations.

I'd like to explore a partnership opportunity that could benefit both our audiences. Specifically, I'm thinking about {partnership_details}.

Would you be open to a brief call to discuss this further?

Best regards,
{sender_name}
{sender_company}
{sender_email}""",
            },
        }

    async def generate_outreach_message(
        self,
        opportunity_type: str,
        opportunity_data: Dict[str, Any],
        sender_info: Dict[str, Any],
        recipient_info: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate a personalized outreach message for a link opportunity.

        Args:
            opportunity_type: Type of opportunity (competitor_backlink, broken_link, etc.)
            opportunity_data: Data about the opportunity
            sender_info: Information about the sender
            recipient_info: Information about the recipient (optional)

        Returns:
            Generated outreach message with subject and body
        """
        template = self.message_templates.get(
            opportunity_type, self.message_templates["competitor_backlink"]
        )

        # Prepare template variables
        variables = {
            "sender_name": sender_info.get("name", ""),
            "sender_company": sender_info.get("company", ""),
            "sender_email": sender_info.get("email", ""),
            "recipient_name": recipient_info.get("name", "there") if recipient_info else "there",
            "domain": opportunity_data.get("domain", ""),
            "source_topic": opportunity_data.get("source_topic", ""),
            "competitor_domain": opportunity_data.get("competitor_domain", ""),
            "topic_area": opportunity_data.get("topic_area", ""),
            "our_topic": opportunity_data.get("our_topic", ""),
            "source_url": opportunity_data.get("source_url", ""),
            "our_url": opportunity_data.get("our_url", ""),
            "section_name": opportunity_data.get("section_name", ""),
            "resource_page_topic": opportunity_data.get("resource_page_topic", ""),
            "topic": opportunity_data.get("topic", ""),
            "guest_post_topic": opportunity_data.get("guest_post_topic", ""),
            "outline": opportunity_data.get("outline", ""),
            "brand_name": opportunity_data.get("brand_name", ""),
            "article_topic": opportunity_data.get("article_topic", ""),
            "mention_context": opportunity_data.get("mention_context", ""),
            "industry": opportunity_data.get("industry", ""),
            "partnership_type": opportunity_data.get("partnership_type", ""),
            "partnership_details": opportunity_data.get("partnership_details", ""),
        }

        # Generate subject and body
        subject = template["subject"].format(**variables)
        body = template["body"].format(**variables)

        return {
            "opportunity_type": opportunity_type,
            "subject": subject,
            "body": body,
            "variables_used": variables,
            "generated_at": datetime.utcnow().isoformat(),
            "personalization_score": self._calculate_personalization_score(variables),
        }

    async def generate_batch_outreach_messages(
        self,
        opportunities: List[Dict[str, Any]],
        sender_info: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Generate outreach messages for multiple opportunities.

        Args:
            opportunities: List of opportunities
            sender_info: Information about the sender

        Returns:
            List of generated outreach messages
        """
        messages = []
        for opportunity in opportunities:
            message = await self.generate_outreach_message(
                opportunity.get("type", "competitor_backlink"),
                opportunity,
                sender_info,
                opportunity.get("recipient_info"),
            )
            messages.append(message)

        return messages

    async def personalize_message(
        self,
        base_message: Dict[str, Any],
        personalization_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Personalize an outreach message with additional context.

        Args:
            base_message: Base outreach message
            personalization_data: Additional personalization data

        Returns:
            Personalized message
        """
        subject = base_message["subject"]
        body = base_message["body"]

        # Add personalization elements
        if personalization_data.get("recipient_recent_content"):
            body = self._add_content_reference(
                body, personalization_data["recipient_recent_content"]
            )

        if personalization_data.get("shared_interests"):
            body = self._add_interest_reference(body, personalization_data["shared_interests"])

        if personalization_data.get("mutual_connections"):
            body = self._add_connection_reference(
                body, personalization_data["mutual_connections"]
            )

        return {
            **base_message,
            "subject": subject,
            "body": body,
            "personalization_level": "high",
            "personalization_elements": list(personalization_data.keys()),
        }

    async def generate_followup_message(
        self,
        original_message: Dict[str, Any],
        followup_number: int = 1,
        response_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate a follow-up message for non-responses.

        Args:
            original_message: Original outreach message
            followup_number: Which follow-up this is (1, 2, 3, etc.)
            response_context: Context about previous responses

        Returns:
            Follow-up message
        """
        followup_templates = {
            1: """Hi {recipient_name},

I wanted to follow up on my previous message about {topic}. I understand you're busy, but I think this could be a great opportunity for both of us.

Would you have 5 minutes for a quick discussion?

Best regards,
{sender_name}""",
            2: """Hi {recipient_name},

Just checking in again on the {topic} opportunity I mentioned. I've had great success with similar initiatives and think your audience would really benefit.

Let me know if you'd like to chat.

Best regards,
{sender_name}""",
            3: """Hi {recipient_name},

Final follow-up on the {topic} opportunity. If you're not interested, no worries! But if you'd like to explore this further, I'm here to help.

Best regards,
{sender_name}""",
        }

        template = followup_templates.get(
            followup_number,
            followup_templates[1],
        )

        followup_body = template.format(
            recipient_name=original_message.get("recipient_name", "there"),
            topic=original_message.get("topic", "opportunity"),
            sender_name=original_message.get("sender_name", ""),
        )

        return {
            "original_message_id": original_message.get("id"),
            "followup_number": followup_number,
            "subject": f"Follow-up: {original_message.get('subject', '')}",
            "body": followup_body,
            "generated_at": datetime.utcnow().isoformat(),
            "is_followup": True,
        }

    def _calculate_personalization_score(self, variables: Dict[str, Any]) -> float:
        """Calculate personalization score based on variables used."""
        filled_variables = sum(1 for v in variables.values() if v and v != "")
        total_variables = len(variables)
        return (filled_variables / total_variables * 100) if total_variables > 0 else 0

    def _add_content_reference(self, body: str, content: str) -> str:
        """Add reference to recipient's recent content."""
        insertion_point = body.find("Best regards")
        if insertion_point > 0:
            reference = f"\nI particularly enjoyed your recent piece on {content}.\n"
            return body[:insertion_point] + reference + body[insertion_point:]
        return body

    def _add_interest_reference(self, body: str, interests: List[str]) -> str:
        """Add reference to shared interests."""
        insertion_point = body.find("Best regards")
        if insertion_point > 0 and interests:
            reference = f"\nI noticed we share an interest in {', '.join(interests[:2])}.\n"
            return body[:insertion_point] + reference + body[insertion_point:]
        return body

    def _add_connection_reference(self, body: str, connections: List[str]) -> str:
        """Add reference to mutual connections."""
        insertion_point = body.find("Best regards")
        if insertion_point > 0 and connections:
            reference = f"\nI see we have mutual connections in the industry.\n"
            return body[:insertion_point] + reference + body[insertion_point:]
        return body
