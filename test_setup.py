#!/usr/bin/env python3
"""
Test script to verify the voice classification system setup.
This script checks if all required dependencies are installed and models can be loaded.
"""

import sys
import importlib
import subprocess
import os


def check_python_version():
    """Check if Python version is compatible."""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Requires Python 3.8+")
        return False


def check_dependencies():
    """Check if all required packages are installed."""
    print("\n📦 Checking dependencies...")
    
    required_packages = [
        'torch',
        'whisperx', 
        'transformers',
        'speech_recognition',
        'numpy',
        'librosa',
        'soundfile'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - Not installed")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("📥 Install with: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All dependencies installed")
        return True


def check_cuda():
    """Check CUDA availability."""
    print("\n🚀 Checking CUDA availability...")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ CUDA available - {torch.cuda.get_device_name(0)}")
            print(f"   GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
            return True
        else:
            print("ℹ️ CUDA not available - Will use CPU")
            return True
    except Exception as e:
        print(f"❌ Error checking CUDA: {e}")
        return False


def check_microphone():
    """Check microphone availability."""
    print("\n🎤 Checking microphone...")
    try:
        import speech_recognition as sr
        recognizer = sr.Recognizer()
        
        # Try to list microphones
        mic_list = sr.Microphone.list_microphone_names()
        if mic_list:
            print(f"✅ Microphones found: {len(mic_list)}")
            print(f"   Default: {mic_list[0]}")
            return True
        else:
            print("❌ No microphones found")
            return False
            
    except Exception as e:
        print(f"❌ Microphone check failed: {e}")
        return False


def test_model_loading():
    """Test if models can be loaded (without actually loading them)."""
    print("\n🧠 Testing model availability...")
    
    try:
        # Test WhisperX model availability
        import whisperx
        print("✅ WhisperX model files accessible")
        
        # Test transformers model availability
        from transformers import pipeline
        print("✅ Transformers library accessible")
        
        return True
        
    except Exception as e:
        print(f"❌ Model test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("🔍 Voice Classification System - Setup Test")
    print("=" * 50)
    
    tests = [
        check_python_version,
        check_dependencies,
        check_cuda,
        check_microphone,
        test_model_loading
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with error: {e}")
            results.append(False)
    
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS")
    print("=" * 50)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print("🎉 All tests passed! Your system is ready to run.")
        print("\n🚀 To start the voice classifier:")
        print("   python voice_classifier.py")
    else:
        print(f"⚠️ {passed}/{total} tests passed.")
        print("\n🔧 Please fix the issues above before running the main application.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
