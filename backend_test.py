import requests
import sys
import json
import websocket
import threading
import time
from datetime import datetime

class SilentCommunicatorAPITester:
    def __init__(self, base_url="https://hearall.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.user_id = "demo-user"
        self.ws_messages = []
        self.ws_connected = False

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'} if not files else {}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                if files:
                    response = requests.post(url, files=files, timeout=30)
                else:
                    response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                except:
                    print(f"   Response: {response.text[:200]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:500]}")

            return success, response.json() if success and response.text else {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_websocket_connection(self):
        """Test WebSocket connection"""
        print(f"\n🔍 Testing WebSocket Connection...")
        self.tests_run += 1
        
        try:
            ws_url = self.base_url.replace('https://', 'wss://').replace('http://', 'ws://') + '/ws'
            print(f"   WebSocket URL: {ws_url}")
            
            def on_message(ws, message):
                self.ws_messages.append(json.loads(message))
                print(f"   WebSocket message received: {message}")

            def on_open(ws):
                self.ws_connected = True
                print("   WebSocket connected successfully")
                # Send a test message
                ws.send("test")

            def on_error(ws, error):
                print(f"   WebSocket error: {error}")

            def on_close(ws, close_status_code, close_msg):
                print("   WebSocket connection closed")

            ws = websocket.WebSocketApp(ws_url,
                                      on_open=on_open,
                                      on_message=on_message,
                                      on_error=on_error,
                                      on_close=on_close)

            # Run WebSocket in a separate thread
            wst = threading.Thread(target=ws.run_forever)
            wst.daemon = True
            wst.start()
            
            # Wait for connection
            time.sleep(3)
            
            if self.ws_connected:
                self.tests_passed += 1
                print("✅ WebSocket connection successful")
                ws.close()
                return True
            else:
                print("❌ WebSocket connection failed")
                return False
                
        except Exception as e:
            print(f"❌ WebSocket test failed - Error: {str(e)}")
            return False

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root Endpoint", "GET", "", 200)

    def test_get_announcements(self):
        """Test getting announcements"""
        return self.run_test("Get Announcements", "GET", "announcements?limit=10", 200)

    def test_create_text_announcement(self):
        """Test creating text announcement"""
        announcement_data = {
            "text": "This is a test emergency announcement for API testing",
            "language": "en"
        }
        success, response = self.run_test(
            "Create Text Announcement",
            "POST",
            "announcements/text",
            200,
            data=announcement_data
        )
        return success, response

    def test_get_preferences(self):
        """Test getting user preferences"""
        return self.run_test(
            "Get User Preferences",
            "GET",
            f"preferences/{self.user_id}",
            200
        )

    def test_create_preferences(self):
        """Test creating user preferences"""
        preferences_data = {
            "user_id": self.user_id,
            "notification_mode": ["visual", "haptic"],
            "categories": ["Emergency", "Safety", "Informational"],
            "language": "en",
            "font_size": "medium",
            "vibration_strength": "medium"
        }
        return self.run_test(
            "Create User Preferences",
            "POST",
            "preferences",
            200,
            data=preferences_data
        )

    def test_update_preferences(self):
        """Test updating user preferences"""
        update_data = {
            "notification_mode": ["visual"],
            "font_size": "large"
        }
        return self.run_test(
            "Update User Preferences",
            "PATCH",
            f"preferences/{self.user_id}",
            200,
            data=update_data
        )

def main():
    print("🚀 Starting Silent Communicator API Tests")
    print("=" * 50)
    
    tester = SilentCommunicatorAPITester()
    
    # Test sequence
    print("\n📡 Testing Basic Connectivity...")
    tester.test_root_endpoint()
    
    print("\n📋 Testing Announcements...")
    tester.test_get_announcements()
    
    # Create a test announcement
    success, announcement = tester.test_create_text_announcement()
    if success:
        print(f"   Created announcement ID: {announcement.get('id', 'N/A')}")
    
    # Test announcements again to see if the new one appears
    tester.test_get_announcements()
    
    print("\n⚙️ Testing User Preferences...")
    tester.test_get_preferences()
    tester.test_create_preferences()
    tester.test_update_preferences()
    
    print("\n🔌 Testing WebSocket Connection...")
    tester.test_websocket_connection()
    
    # Final results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️ Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())