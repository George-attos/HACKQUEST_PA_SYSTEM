#!/usr/bin/env python3
"""
Airport Alerts System Setup
===========================

This script sets up the complete Airport Alerts system with:
- Wi-Fi hotspot creation
- Web server for mobile portal
- WebSocket notification broadcaster
- AI voice classifier integration
- Haptic feedback based on emergency levels
"""

import subprocess
import sys
import os
import time
import threading
import webbrowser
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_requirements():
    """Check if all requirements are met."""
    print("🔍 Checking system requirements...")
    
    # Check if running as administrator (Windows)
    if os.name == 'nt':
        try:
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin()
            if not is_admin:
                print("❌ Please run as Administrator to create Wi-Fi hotspot")
                return False
        except:
            print("⚠️ Could not check admin privileges")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    
    print("✅ System requirements met")
    return True

def install_dependencies():
    """Install required Python packages."""
    print("📦 Installing dependencies...")
    
    # Install main requirements
    if not run_command("pip install -r requirements.txt", "Installing main requirements"):
        return False
    
    # Install backend requirements
    if not run_command("pip install -r requirements_backend.txt", "Installing backend requirements"):
        return False
    
    # Install notification system requirements
    if not run_command("pip install -r notification_system/requirements.txt", "Installing notification requirements"):
        return False
    
    print("✅ All dependencies installed")
    return True

def setup_hotspot():
    """Set up Wi-Fi hotspot."""
    print("📡 Setting up Wi-Fi hotspot...")
    
    # Stop existing hosted network
    run_command("netsh wlan stop hostednetwork", "Stopping existing hotspot")
    
    # Configure hosted network
    if not run_command("netsh wlan set hostednetwork mode=allow ssid=AirportAlerts key=12345678", "Configuring hotspot"):
        return False
    
    # Start hosted network
    if not run_command("netsh wlan start hostednetwork", "Starting hotspot"):
        return False
    
    print("✅ Wi-Fi hotspot 'AirportAlerts' created (Password: 12345678)")
    return True

def start_web_server():
    """Start the web server for mobile portal."""
    print("🌐 Starting web server...")
    
    # Change to notification system directory
    os.chdir("notification_system")
    
    # Start HTTP server in background
    try:
        server_process = subprocess.Popen([
            sys.executable, "-m", "http.server", "80"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        print("✅ Web server started on port 80")
        return server_process
    except Exception as e:
        print(f"❌ Failed to start web server: {e}")
        return None

def start_notification_broadcaster():
    """Start the WebSocket notification broadcaster."""
    print("📢 Starting notification broadcaster...")
    
    try:
        broadcaster_process = subprocess.Popen([
            sys.executable, "notification_broadcaster.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        print("✅ Notification broadcaster started")
        return broadcaster_process
    except Exception as e:
        print(f"❌ Failed to start broadcaster: {e}")
        return None

def start_ai_integration():
    """Start the AI voice classifier integration."""
    print("🤖 Starting AI integration...")
    
    try:
        ai_process = subprocess.Popen([
            sys.executable, "ai_integration.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        print("✅ AI integration started")
        return ai_process
    except Exception as e:
        print(f"❌ Failed to start AI integration: {e}")
        return None

def show_instructions():
    """Show setup instructions to user."""
    print("\n" + "="*60)
    print("🎯 AIRPORT ALERTS SYSTEM SETUP COMPLETE!")
    print("="*60)
    print("\n📱 MOBILE DEVICE SETUP:")
    print("1. Connect to WiFi: 'AirportAlerts'")
    print("2. Password: 12345678")
    print("3. Open browser and go to: http://192.168.137.1")
    print("4. Allow notifications when prompted")
    print("\n🎤 VOICE CLASSIFICATION:")
    print("- Speak announcements clearly for 15+ seconds")
    print("- System will classify and send alerts automatically")
    print("- High priority alerts will have strong vibration")
    print("- Medium priority alerts will have medium vibration")
    print("- Low priority alerts will have light vibration")
    print("\n🔧 SYSTEM COMPONENTS:")
    print("- Web Server: http://192.168.137.1 (Mobile Portal)")
    print("- WebSocket: ws://192.168.137.1:8080 (Real-time notifications)")
    print("- AI Classifier: Processing voice input")
    print("- Notification Broadcaster: Sending alerts to devices")
    print("\n📊 EMERGENCY LEVELS:")
    print("- 🚨 HIGH: Strong vibration + screen blinking + urgent notification")
    print("- ⚠️ MEDIUM: Medium vibration + standard notification")
    print("- ℹ️ LOW: Light vibration + simple notification")
    print("\n🛑 TO STOP THE SYSTEM:")
    print("Press Ctrl+C in this terminal")
    print("="*60)

def main():
    """Main setup function."""
    print("🚀 Airport Alerts System Setup")
    print("="*50)
    
    # Check requirements
    if not check_requirements():
        print("❌ Setup failed due to missing requirements")
        return
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed during dependency installation")
        return
    
    # Set up hotspot
    if not setup_hotspot():
        print("❌ Setup failed during hotspot creation")
        return
    
    # Start services
    print("\n🔄 Starting system services...")
    
    web_server = start_web_server()
    if not web_server:
        print("❌ Failed to start web server")
        return
    
    # Wait a moment for web server to start
    time.sleep(2)
    
    broadcaster = start_notification_broadcaster()
    if not broadcaster:
        print("❌ Failed to start notification broadcaster")
        return
    
    # Wait for broadcaster to start
    time.sleep(3)
    
    ai_integration = start_ai_integration()
    if not ai_integration:
        print("❌ Failed to start AI integration")
        return
    
    # Show instructions
    show_instructions()
    
    try:
        # Keep system running
        print("\n🔄 System is running... Press Ctrl+C to stop")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping Airport Alerts System...")
        
        # Stop processes
        if web_server:
            web_server.terminate()
        if broadcaster:
            broadcaster.terminate()
        if ai_integration:
            ai_integration.terminate()
        
        # Stop hotspot
        run_command("netsh wlan stop hostednetwork", "Stopping hotspot")
        
        print("✅ System stopped successfully")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Setup interrupted by user")
    except Exception as e:
        print(f"❌ Setup error: {e}")
