#!/usr/bin/env python3
"""
Notification Broadcaster for Airport Alerts
===========================================

This script receives AI classification results and broadcasts them to connected devices
via WebSocket with different haptic patterns based on emergency levels.
"""

import asyncio
import websockets
import json
import time
import threading
from datetime import datetime
from typing import Dict, List, Set
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NotificationBroadcaster:
    def __init__(self):
        self.connected_clients: Set[websockets.WebSocketServerProtocol] = set()
        self.alert_queue = []
        self.running = False
        
    async def register_client(self, websocket, path):
        """Register a new client connection."""
        self.connected_clients.add(websocket)
        logger.info(f"Client connected. Total clients: {len(self.connected_clients)}")
        
        try:
            # Send welcome message
            await websocket.send(json.dumps({
                "type": "welcome",
                "message": "Connected to Airport Alerts",
                "timestamp": datetime.now().isoformat()
            }))
            
            # Keep connection alive
            async for message in websocket:
                data = json.loads(message)
                if data.get("type") == "ping":
                    await websocket.send(json.dumps({"type": "pong"}))
                    
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            self.connected_clients.remove(websocket)
            logger.info(f"Client disconnected. Total clients: {len(self.connected_clients)}")
    
    async def broadcast_alert(self, alert_data: Dict):
        """Broadcast alert to all connected clients."""
        if not self.connected_clients:
            logger.warning("No clients connected to broadcast alert")
            return
            
        # Determine priority and haptic pattern
        priority = self.determine_priority(alert_data)
        haptic_pattern = self.get_haptic_pattern(priority)
        
        notification = {
            "type": "alert",
            "title": alert_data.get("title", "Airport Alert"),
            "message": alert_data.get("message", ""),
            "priority": priority,
            "timestamp": datetime.now().isoformat(),
            "haptic_pattern": haptic_pattern,
            "category": alert_data.get("category", "General"),
            "confidence": alert_data.get("confidence", 0.0),
            "alert_level": alert_data.get("alert_level", "Normal")
        }
        
        # Broadcast to all connected clients
        disconnected_clients = set()
        for client in self.connected_clients:
            try:
                await client.send(json.dumps(notification))
                logger.info(f"Alert broadcasted to client: {priority} priority")
            except websockets.exceptions.ConnectionClosed:
                disconnected_clients.add(client)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected_clients.add(client)
        
        # Remove disconnected clients
        self.connected_clients -= disconnected_clients
        
        # Store alert for history
        self.alert_queue.append(notification)
        if len(self.alert_queue) > 50:  # Keep only last 50 alerts
            self.alert_queue.pop(0)
    
    def determine_priority(self, alert_data: Dict) -> str:
        """Determine priority level based on alert data."""
        confidence = alert_data.get("confidence", 0.0)
        alert_level = alert_data.get("alert_level", "Normal")
        category = alert_data.get("category", "").lower()
        
        # High priority indicators
        high_priority_keywords = [
            "emergency", "evacuation", "fire", "security", "danger", 
            "urgent", "critical", "immediate", "alert", "warning"
        ]
        
        # Check for high priority conditions
        if (alert_level == "HIGH PRIORITY" and confidence > 0.8) or \
           any(keyword in category.lower() for keyword in high_priority_keywords) or \
           any(keyword in alert_data.get("message", "").lower() for keyword in high_priority_keywords):
            return "high"
        
        # Medium priority conditions
        elif confidence > 0.6 or alert_level == "HIGH PRIORITY":
            return "medium"
        
        # Default to low priority
        else:
            return "low"
    
    def get_haptic_pattern(self, priority: str) -> List[int]:
        """Get haptic vibration pattern based on priority."""
        patterns = {
            "high": [300, 150, 300, 150, 300, 150, 300, 150, 300],  # Strong, urgent
            "medium": [200, 100, 200, 100, 200],  # Medium
            "low": [100, 50, 100]  # Light
        }
        return patterns.get(priority, [200, 100, 200])
    
    async def start_server(self, host="0.0.0.0", port=8080):
        """Start the WebSocket server."""
        logger.info(f"Starting notification broadcaster on {host}:{port}")
        
        async with websockets.serve(self.register_client, host, port):
            logger.info("Notification broadcaster is running")
            self.running = True
            
            # Keep server running
            await asyncio.Future()  # Run forever
    
    def get_connected_count(self) -> int:
        """Get number of connected clients."""
        return len(self.connected_clients)
    
    def get_alert_history(self) -> List[Dict]:
        """Get recent alert history."""
        return self.alert_queue[-10:]  # Last 10 alerts

# Global broadcaster instance
broadcaster = NotificationBroadcaster()

async def main():
    """Main function to start the broadcaster."""
    try:
        await broadcaster.start_server()
    except KeyboardInterrupt:
        logger.info("Shutting down notification broadcaster...")
    except Exception as e:
        logger.error(f"Error starting broadcaster: {e}")

if __name__ == "__main__":
    print("🚀 Starting Airport Alerts Notification Broadcaster...")
    print("📡 WebSocket server will run on ws://192.168.137.1:8080")
    print("📱 Connect mobile devices to AirportAlerts WiFi")
    print("🎤 AI voice classifier will send alerts here...")
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Notification broadcaster stopped.")
    except Exception as e:
        print(f"❌ Error: {e}")
