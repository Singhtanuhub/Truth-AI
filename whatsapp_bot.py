"""
WhatsApp Bot Integration using Twilio
No circular imports - uses API calls
"""

from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
import logging
from typing import Dict

from config import config
from api.api_client import InternalAPIClient

logger = logging.getLogger(__name__)

# Initialize Twilio client
twilio_client = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)

class WhatsAppBot:
    """
    WhatsApp Bot for handling incoming messages
    """
    
    def __init__(self):
        self.api_client = InternalAPIClient()
    
    async def handle_incoming_message(self, request: Request) -> PlainTextResponse:
        """Handle incoming WhatsApp messages"""
        try:
            # Parse incoming message
            form_data = await request.form()
            incoming_msg = form_data.get('Body', '')
            sender = form_data.get('From', '')
            
            logger.info(f"Received message from {sender}: {incoming_msg[:100]}")
            
            # Analyze using internal API client
            analysis_result = self.api_client.analyze_text(incoming_msg, "WhatsApp")
            
            if not analysis_result:
                analysis_result = {
                    "credibility_score": 50,
                    "is_fake": False,
                    "is_scam": False,
                    "explanation": {"summary": "Analysis temporarily unavailable"}
                }
            
            # Generate response
            response_text = self._generate_response(analysis_result)
            
            # Send response back
            resp = MessagingResponse()
            resp.message(response_text)
            
            # Send detailed analysis if low credibility
            if analysis_result.get('credibility_score', 100) < 70:
                detailed_msg = self._generate_detailed_explanation(analysis_result)
                resp.message(detailed_msg)
            
            return PlainTextResponse(str(resp))
            
        except Exception as e:
            logger.error(f"Error handling WhatsApp message: {str(e)}")
            resp = MessagingResponse()
            resp.message("⚠️ Sorry, I'm having trouble processing your message. Please try again later.")
            return PlainTextResponse(str(resp))
    
    def _generate_response(self, analysis: Dict) -> str:
        """Generate user-friendly response"""
        is_fake = analysis.get('is_fake', False)
        is_scam = analysis.get('is_scam', False)
        credibility = analysis.get('credibility_score', 50)
        
        if is_scam:
            return (
                f"🚨 *SCAM ALERT!*\n\n"
                f"This message appears to be a financial scam.\n"
                f"⚠️ Credibility Score: {credibility}/100\n\n"
                f"❌ DO NOT share personal information or send money.\n"
                f"✅ Report this message to cybercrime.gov.in"
            )
        elif is_fake:
            return (
                f"⚠️ *MISINFORMATION DETECTED*\n\n"
                f"This content is likely fake news.\n"
                f"📊 Credibility Score: {credibility}/100\n\n"
                f"🔍 Always verify news from official sources!"
            )
        else:
            return (
                f"✅ *CONTENT APPEARS LEGITIMATE*\n\n"
                f"📊 Credibility Score: {credibility}/100\n\n"
                f"👍 No major red flags detected."
            )
    
    def _generate_detailed_explanation(self, analysis: Dict) -> str:
        """Generate detailed explanation"""
        explanation = analysis.get('explanation', {})
        
        msg = "📋 *Detailed Analysis:*\n\n"
        
        if explanation.get('manipulation_techniques'):
            msg += "🎭 *Manipulation Techniques Detected:*\n"
            for technique in explanation['manipulation_techniques'][:3]:
                msg += f"• {technique}\n"
            msg += "\n"
        
        msg += "💡 *What you can do:*\n"
        msg += "• Don't share unverified information\n"
        msg += "• Check official government sources\n"
        msg += "• Report suspicious content\n"
        
        return msg


# FastAPI routes for WhatsApp webhook
def setup_whatsapp_routes(app: FastAPI):
    """Setup WhatsApp webhook routes"""
    bot = WhatsAppBot()
    
    @app.post("/api/v1/whatsapp/webhook")
    async def whatsapp_webhook(request: Request):
        """Webhook endpoint for WhatsApp messages"""
        return await bot.handle_incoming_message(request)
    
    @app.get("/api/v1/whatsapp/status")
    async def whatsapp_status():
        """Check WhatsApp bot status"""
        return {"status": "active", "bot_name": "Misinformation Detector"}