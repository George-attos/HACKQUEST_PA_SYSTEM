#!/usr/bin/env python3
"""
Test Alert Generator for Airport Alerts
======================================

This script generates test alerts to verify the notification system.
"""

import asyncio
import websockets
import json
import time
from datetime import datetime

async def send_test_alert():
    """Send a test alert to the broadcaster."""
    try:
        # Connect to broadcaster
        uri = "ws://192.168.137.1:8080"
        async with websockets.connect(uri) as websocket:
            
            # Test alerts with different priorities
            test_alerts = [
                {
                    "type": "alert",
                    "title": "🚨 URGENT: Security Alert",
                    "message": "Emergency evacuation required. Please proceed to the nearest exit immediately.",
                    "priority": "high",
                    "timestamp": datetime.now().isoformat(),
                    "haptic_pattern": [300, 150, 300, 150, 300, 150, 300, 150, 300],
                    "category": "Security Alert",
                    "confidence": 0.95,
                    "alert_level": "HIGH PRIORITY"
                },
                {
                    "type": "alert",
                    "title": "📢 Flight Update",
                    "message": "Flight AA123 has been delayed by 30 minutes. Please check the departure board for updates.",
                    "priority": "medium",
                    "timestamp": datetime.now().isoformat(),
                    "haptic_pattern": [200, 100, 200, 100, 200],
                    "category": "Flight Update",
                    "confidence": 0.78,
                    "alert_level": "Normal"
                },
                {
                    "type": "alert",
                    "title": "📢 General Info",
                    "message": "The airport gift shop is now open on the second floor.",
                    "priority": "low",
                    "timestamp": datetime.now().isoformat(),
                    "haptic_pattern": [100, 50, 100],
                    "category": "General Info",
                    "confidence": 0.65,
                    "alert_level": "Normal"
                }
            ]
            
            print("🧪 Sending test alerts...")
            
            for i, alert in enumerate(test_alerts):
                print(f"📤 Sending alert {i+1}: {alert['title']}")
                await websocket.send(json.dumps(alert))
                await asyncio.sleep(3)  # Wait 3 seconds between alerts
            
            print("✅ Test alerts sent successfully!")
            
    except Exception as e:
        print(f"❌ Error sending test alerts: {e}")

async def main():
    """Main function."""
    print("🧪 Airport Alerts Test System")
    print("=" * 40)
    print("📡 Connecting to broadcaster...")
    print("📤 Sending test alerts...")
    print("📱 Check connected devices for notifications...")
    print("=" * 40)
    
    try:
        await send_test_alert()
    except KeyboardInterrupt:
        print("\n👋 Test stopped.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Test stopped.")
    except Exception as e:
        print(f"❌ Error: {e}")
