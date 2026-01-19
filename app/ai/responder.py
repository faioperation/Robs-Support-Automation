from openai import AsyncOpenAI
from loguru import logger
from app.core.config import settings
from app.ai.prompts import RESPONDER_SYSTEM_PROMPT, RESPONDER_USER_PROMPT

class TicketResponder:
    """
    Generates save-the-sale responses for tickets using OpenAI.
    """
    def __init__(self, api_key: str = None, model: str = None):
        self.client = AsyncOpenAI(api_key=api_key or settings.OPENAI_API_KEY)
        self.model = model or settings.OPENAI_MODEL

    async def generate_response(self, ticket_text: str, intent: str) -> str:
        """
        Generates a polite, save-the-sale focused response based on the ticket and intent.
        """
        logger.info(f"Generating response for intent: {intent}")
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": RESPONDER_SYSTEM_PROMPT},
                    {"role": "user", "content": RESPONDER_USER_PROMPT.format(ticket_text=ticket_text, intent=intent)}
                ]
            )
            
            generated_text = response.choices[0].message.content
            logger.success("Generated response successfully.")
            return generated_text

        except Exception as e:
            logger.error(f"Error generating ticket response: {str(e)}")
            return "Thank you for contacting us. We have received your request and will get back to you shortly."
