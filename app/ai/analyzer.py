import json
from openai import AsyncOpenAI
from loguru import logger
from app.core.config import settings
from app.ai.prompts import ANALYZE_INTENT_SYSTEM_PROMPT, ANALYZE_INTENT_USER_PROMPT

class TicketAnalyzer:
    """
    Analyzes ticket text to identify intent using OpenAI.
    """
    def __init__(self, api_key: str = None, model: str = None):
        self.client = AsyncOpenAI(api_key=api_key or settings.OPENAI_API_KEY)
        self.model = model or settings.OPENAI_MODEL

    async def analyze_intent(self, ticket_text: str) -> str:
        """
        Classifies the intent of the ticket text.
        Returns one of: REFUND, SUPPORT, UNKNOWN
        """
        logger.info("Analyzing ticket intent...")
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": ANALYZE_INTENT_SYSTEM_PROMPT},
                    {"role": "user", "content": ANALYZE_INTENT_USER_PROMPT.format(ticket_text=ticket_text)}
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            data = json.loads(content)
            intent = data.get("intent", "UNKNOWN").upper()
            
            logger.success(f"Identified intent: {intent}")
            return intent

        except Exception as e:
            logger.error(f"Error analyzing ticket intent: {str(e)}")
            return "UNKNOWN"
