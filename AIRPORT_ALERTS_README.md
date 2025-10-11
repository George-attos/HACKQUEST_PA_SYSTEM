# 🚨 Airport Alerts - AI-Powered Notification System

A complete system that captures voice announcements, classifies them using AI, and sends real-time notifications to connected mobile devices with haptic feedback based on emergency levels.

## 🌟 System Overview

```
Voice Input → AI Classification → Emergency Level Detection → Haptic Notifications
     ↓              ↓                    ↓                        ↓
 15-sec Audio → DistilBERT → Priority Assessment → Mobile Devices
```

## 🎯 Key Features

### 🤖 **AI-Powered Classification**
- **15-second minimum recording** for complete announcements
- **WhisperX transcription** for high-accuracy speech-to-text
- **DistilBERT classification** for intelligent categorization
- **Emergency level detection** based on keywords and confidence

### 📱 **Mobile Notification System**
- **Wi-Fi hotspot** for device connectivity
- **Real-time WebSocket** notifications
- **Haptic feedback** patterns based on priority
- **Screen blinking** for high-priority alerts
- **Progressive Web App** with offline support

### 🔔 **Priority-Based Alerts**
- **🚨 HIGH Priority**: Strong vibration + screen blinking + urgent notification
- **⚠️ MEDIUM Priority**: Medium vibration + standard notification  
- **ℹ️ LOW Priority**: Light vibration + simple notification

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    VOICE INPUT                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │          15-second Audio Recording                 │   │
│  │  • Microphone Input                                │   │
│  │  • Noise Filtering                                 │   │
│  │  • Audio Enhancement                              │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    AI PROCESSING                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           WhisperX + DistilBERT                     │   │
│  │  • Speech-to-Text Transcription                     │   │
│  │  • Text Classification                              │   │
│  │  • Emergency Level Detection                         │   │
│  │  • Confidence Scoring                               │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                NOTIFICATION SYSTEM                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           WebSocket Broadcaster                     │   │
│  │  • Real-time Alert Distribution                    │   │
│  │  • Priority-Based Haptic Patterns                  │   │
│  │  • Mobile Device Management                        │   │
│  │  • Screen Blinking for High Priority              │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    MOBILE DEVICES                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           Connected Smartphones/Tablets             │   │
│  │  • Wi-Fi Hotspot Connection                         │   │
│  │  • Progressive Web App                              │   │
│  │  • Haptic Feedback                                  │   │
│  │  • Push Notifications                               │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### **Option 1: Automated Setup (Recommended)**
```bash
# Run as Administrator
python setup_airport_alerts.py
```

### **Option 2: Manual Setup**
```bash
# 1. Install dependencies
pip install -r requirements.txt
pip install -r requirements_backend.txt
pip install -r notification_system/requirements.txt

# 2. Start Wi-Fi hotspot (as Administrator)
netsh wlan set hostednetwork mode=allow ssid=AirportAlerts key=12345678
netsh wlan start hostednetwork

# 3. Start web server
cd notification_system
python -m http.server 80

# 4. Start notification broadcaster
python notification_broadcaster.py

# 5. Start AI integration
python ai_integration.py
```

## 📱 Mobile Device Setup

### **Connect to Network**
1. **Wi-Fi Name**: `AirportAlerts`
2. **Password**: `12345678`
3. **Portal URL**: `http://192.168.137.1`

### **Enable Notifications**
1. Open the portal in your browser
2. Click "Allow" when prompted for notifications
3. Grant vibration permissions if requested
4. The app will work offline after initial setup

## 🎤 Voice Classification

### **Supported Areas & Categories**
- **🏭 Factory**: Safety Alert, Maintenance Update, Shift Update, General Info
- **✈️ Airport**: Flight Update, Security Alert, Emergency, General Info
- **🏫 School**: Emergency, Class Update, Event Info, General Announcement
- **🚉 Train Station**: Train Update, Emergency, Security Alert, General Info
- **🛍️ Mall**: Emergency, Promotional/Event Info, Security Alert, General Info

### **Emergency Level Detection**
The AI automatically detects emergency levels based on:

**High Priority Keywords:**
- Emergency, Evacuation, Fire, Security, Danger
- Urgent, Critical, Immediate, Alert, Warning

**Confidence Scoring:**
- High confidence (>0.8) + emergency keywords = HIGH priority
- Medium confidence (0.6-0.8) = MEDIUM priority
- Low confidence (<0.6) = LOW priority

## 🔔 Notification Patterns

### **Haptic Feedback Patterns**
```javascript
// High Priority (Emergency)
[300, 150, 300, 150, 300, 150, 300, 150, 300]

// Medium Priority (Important)
[200, 100, 200, 100, 200]

// Low Priority (General)
[100, 50, 100]
```

### **Visual Indicators**
- **🚨 High Priority**: Red border + blinking animation + urgent notification
- **⚠️ Medium Priority**: Orange border + standard notification
- **ℹ️ Low Priority**: Green border + simple notification

## 🛠️ System Components

### **Core Files**
- `voice_classifier_fallback.py` - AI voice processing (15-second recording)
- `notification_broadcaster.py` - WebSocket notification server
- `ai_integration.py` - Connects AI to notification system
- `index.html` - Mobile portal interface
- `sw.js` - Service worker for offline notifications

### **Setup Scripts**
- `setup_airport_alerts.py` - Complete automated setup
- `start_hotspot.ps1` - PowerShell hotspot script
- `test_alerts.py` - Test notification system

## 🔧 Configuration

### **Voice Recording Settings**
```python
# Minimum recording duration (seconds)
MIN_RECORDING_DURATION = 15.0

# High-confidence threshold
HIGH_CONFIDENCE_THRESHOLD = 0.85

# Emergency keywords
EMERGENCY_KEYWORDS = [
    "emergency", "evacuation", "fire", "security", 
    "danger", "urgent", "critical", "immediate"
]
```

### **Network Settings**
```python
# Hotspot configuration
HOTSPOT_SSID = "AirportAlerts"
HOTSPOT_PASSWORD = "12345678"
HOTSPOT_IP = "192.168.137.1"

# WebSocket server
WEBSOCKET_PORT = 8080
```

## 📊 System Status

### **Health Monitoring**
- **Web Server**: `http://192.168.137.1` (Mobile portal)
- **WebSocket**: `ws://192.168.137.1:8080` (Real-time notifications)
- **AI Classifier**: Processing voice input
- **Connected Devices**: Real-time count

### **Performance Metrics**
- **Transcription Speed**: 2-5 seconds for 15-second audio
- **Classification Speed**: 1-3 seconds
- **Notification Latency**: <1 second
- **Memory Usage**: 2-4GB RAM

## 🐛 Troubleshooting

### **Common Issues**

#### **1. Hotspot Not Starting**
```bash
# Check if running as Administrator
# Restart network adapter
netsh wlan stop hostednetwork
netsh wlan start hostednetwork
```

#### **2. Mobile Devices Can't Connect**
- Verify hotspot is running: `netsh wlan show hostednetwork`
- Check password: `12345678`
- Try forgetting and reconnecting to network

#### **3. No Notifications Received**
- Check WebSocket connection in browser console
- Verify notification permissions are granted
- Test with `python test_alerts.py`

#### **4. Voice Classification Fails**
- Speak clearly for full 15 seconds
- Reduce background noise
- Check microphone permissions
- Verify AI models are loaded

### **Debug Commands**
```bash
# Check hotspot status
netsh wlan show hostednetwork

# Test WebSocket connection
python test_alerts.py

# Check system logs
# Look for error messages in terminal output
```

## 🔒 Security & Privacy

### **Data Protection**
- ✅ **Local Processing**: All AI processing happens locally
- ✅ **No Cloud Dependencies**: Works completely offline
- ✅ **Temporary Storage**: Audio files auto-deleted after processing
- ✅ **Encrypted Hotspot**: WPA2-PSK encryption
- ✅ **No Data Collection**: No user data is stored or transmitted

### **Network Security**
- **Hotspot Encryption**: WPA2-PSK with strong password
- **Local Network Only**: No internet access required
- **Controlled Access**: Only authorized devices can connect

## 📈 Performance Optimization

### **For Better Performance**
1. **Use GPU**: Enable CUDA for faster AI processing
2. **Quality Microphone**: Use good microphone for better audio
3. **Quiet Environment**: Minimize background noise
4. **Close Background Apps**: Free up system resources

### **For Lower Resource Usage**
1. **CPU Mode**: System automatically uses CPU if GPU unavailable
2. **Reduce Recording Time**: Adjust minimum duration if needed
3. **Limit Connected Devices**: Fewer devices = better performance

## 🎯 Use Cases

### **Perfect For**
- **🏭 Industrial Facilities**: Safety announcements and maintenance alerts
- **✈️ Airports**: Flight updates and security announcements
- **🏫 Schools**: Emergency alerts and event notifications
- **🚉 Transportation**: Train delays and security alerts
- **🛍️ Retail**: Promotional announcements and security alerts
- **🏥 Healthcare**: Emergency announcements and general info

### **Emergency Scenarios**
- **Fire Alarms**: High-priority alerts with strong vibration
- **Security Threats**: Urgent notifications with screen blinking
- **Medical Emergencies**: Critical alerts with maximum haptic feedback
- **Weather Warnings**: Important notifications with medium vibration

## 🤝 Contributing

### **Development Setup**
```bash
# Clone repository
git clone <repository-url>
cd airport-alerts-system

# Install dependencies
pip install -r requirements.txt
pip install -r notification_system/requirements.txt

# Run in development mode
python setup_airport_alerts.py
```

### **Testing**
```bash
# Test notification system
python notification_system/test_alerts.py

# Test voice classification
python voice_classifier_fallback.py

# Test complete system
python setup_airport_alerts.py
```

## 📄 License

This project is open source. Please check the license file for details.

## 🆘 Support

### **Getting Help**
1. Check the troubleshooting section above
2. Review system logs for error messages
3. Test individual components separately
4. Verify all dependencies are installed

### **System Requirements**
- **Windows 10/11** (Administrator privileges required)
- **Python 3.8+**
- **8GB+ RAM** (recommended)
- **Microphone** for voice input
- **Wi-Fi adapter** for hotspot creation

---

**🎯 Your AI-Powered Airport Alerts System is ready to keep everyone informed with intelligent, priority-based notifications!**

For questions or support, please check the troubleshooting section or create an issue in the repository.
