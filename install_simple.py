#!/usr/bin/env python3
"""
Simple Windows Installation Script for Voice Classification System
================================================================

This script provides a simplified installation approach for Windows users.
"""

import sys
import os
import subprocess


def install_package(package_name):
    """Install a single package using pip."""
    print(f"Installing {package_name}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
        print(f"✅ {package_name} installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package_name}: {e}")
        return False


def main():
    """Main installation process."""
    print("🚀 Simple Voice Classification System Installation")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Upgrade pip first
    print("\n📦 Upgrading pip...")
    install_package("--upgrade pip")
    
    # Install packages in order of dependency
    packages = [
        "setuptools",
        "wheel",
        "numpy",
        "scipy", 
        "torch",
        "transformers",
        "speechrecognition",
        "pyaudio",
        "librosa",
        "soundfile",
        "ffmpeg-python",
        "whisperx",
        "tqdm",
        "colorama"
    ]
    
    failed_packages = []
    
    for package in packages:
        if not install_package(package):
            failed_packages.append(package)
    
    print("\n" + "=" * 50)
    print("📊 INSTALLATION SUMMARY")
    print("=" * 50)
    
    if failed_packages:
        print(f"❌ {len(failed_packages)} packages failed to install:")
        for package in failed_packages:
            print(f"  - {package}")
        print("\n🔧 You may need to install these manually:")
        for package in failed_packages:
            print(f"   pip install {package}")
    else:
        print("✅ All packages installed successfully!")
    
    # Test imports
    print("\n🔍 Testing imports...")
    test_imports = [
        "torch",
        "transformers", 
        "speech_recognition",
        "numpy",
        "scipy"
    ]
    
    for module in test_imports:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module}")
    
    print("\n🎉 Installation complete!")
    print("Run: python voice_classifier.py")


if __name__ == "__main__":
    main()

