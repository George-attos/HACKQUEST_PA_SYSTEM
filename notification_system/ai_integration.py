#!/usr/bin/env python3
"""
AI Integration for Airport Alerts
=================================

This script integrates the voice classifier with the notification broadcaster,
sending real-time alerts to connected devices based on AI classification results.
"""

import asyncio
import websockets
import json
import time
import threading
import subprocess
import sys
import os
from datetime import datetime
from typing import Dict, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIIntegration:
    def __init__(self):
        self.broadcaster_url = "ws://192.168.137.1:8080"
        self.websocket = None
        self.connected = False
        
    async def connect_to_broadcaster(self):
        """Connect to the notification broadcaster."""
        max_retries = 10
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                logger.info(f"Attempting to connect to broadcaster... (attempt {retry_count + 1})")
                self.websocket = await websockets.connect(self.broadcaster_url)
                self.connected = True
                logger.info("✅ Connected to notification broadcaster")
                return True
            except Exception as e:
                logger.warning(f"Connection failed: {e}")
                retry_count += 1
                if retry_count < max_retries:
                    await asyncio.sleep(5)  # Wait 5 seconds before retry
                else:
                    logger.error("❌ Failed to connect to broadcaster after all retries")
                    return False
    
    async def send_alert(self, classification_result: Dict):
        """Send alert to broadcaster."""
        if not self.connected or not self.websocket:
            logger.error("Not connected to broadcaster")
            return False
        
        try:
            # Format the alert data
            alert_data = {
                "title": self.get_alert_title(classification_result),
                "message": classification_result.get("original_text", ""),
                "category": classification_result.get("predicted_label", ""),
                "confidence": classification_result.get("confidence", 0.0),
                "alert_level": classification_result.get("alert_level", "Normal"),
                "timestamp": datetime.now().isoformat()
            }
            
            # Send to broadcaster
            await self.websocket.send(json.dumps({
                "type": "alert",
                "data": alert_data
            }))
            
            logger.info(f"📢 Alert sent: {alert_data['title']} ({alert_data['category']})")
            return True
            
        except Exception as e:
            logger.error(f"Error sending alert: {e}")
            return False
    
    def get_alert_title(self, result: Dict) -> str:
        """Generate alert title based on classification."""
        category = result.get("predicted_label", "General Alert")
        alert_level = result.get("alert_level", "Normal")
        
        if alert_level == "HIGH PRIORITY":
            return f"🚨 URGENT: {category}"
        else:
            return f"📢 {category}"
    
    async def process_voice_classification(self, area: str, categories: list, transcribed_text: str):
        """Process voice classification and send alert."""
        try:
            # Import the voice classifier
            sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from voice_classifier_fallback import VoiceClassifier
            
            # Create classifier instance
            classifier = VoiceClassifier()
            
            # Load models
            if not classifier.load_models():
                logger.error("Failed to load voice classifier models")
                return False
            
            # Classify the text
            result = classifier.classify_text(transcribed_text, area, categories)
            
            if result:
                # Send alert to broadcaster
                await self.send_alert(result)
                return True
            else:
                logger.warning("Classification failed")
                return False
                
        except Exception as e:
            logger.error(f"Error in voice classification: {e}")
            return False
    
    async def start_voice_monitoring(self):
        """Start monitoring for voice input and processing."""
        logger.info("🎤 Starting voice monitoring...")
        
        # Connect to broadcaster
        if not await self.connect_to_broadcaster():
            logger.error("Cannot start voice monitoring without broadcaster connection")
            return
        
        # Import voice classifier
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from voice_classifier_fallback import VoiceClassifier
        
        # Create classifier
        classifier = VoiceClassifier()
        if not classifier.load_models():
            logger.error("Failed to load voice classifier")
            return
        
        logger.info("✅ Voice monitoring started. Speak announcements to trigger alerts...")
        
        try:
            while True:
                # Get area and categories (you can modify this for your specific setup)
                area = "airport"  # Default area
                categories = ["Flight Update", "Security Alert", "Emergency", "General Info"]
                
                # Capture audio
                audio = classifier.capture_audio(min_duration=15.0)
                if audio is None:
                    logger.warning("Failed to capture audio, retrying...")
                    await asyncio.sleep(2)
                    continue
                
                # Transcribe audio
                text = classifier.transcribe_live_audio(audio)
                if not text:
                    logger.warning("Failed to transcribe audio, retrying...")
                    await asyncio.sleep(2)
                    continue
                
                logger.info(f"📝 Transcribed: {text}")
                
                # Process classification
                await self.process_voice_classification(area, categories, text)
                
                # Wait before next recording
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("Voice monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in voice monitoring: {e}")
        finally:
            if self.websocket:
                await self.websocket.close()

async def main():
    """Main function."""
    print("🤖 AI Integration for Airport Alerts")
    print("=" * 50)
    print("📡 Connecting to notification broadcaster...")
    print("🎤 Voice monitoring will start after connection...")
    print("📱 Alerts will be sent to connected devices...")
    print("=" * 50)
    
    integration = AIIntegration()
    
    try:
        await integration.start_voice_monitoring()
    except KeyboardInterrupt:
        print("\n👋 AI Integration stopped.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 AI Integration stopped.")
    except Exception as e:
        print(f"❌ Error: {e}")
