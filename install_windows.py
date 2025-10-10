#!/usr/bin/env python3
"""
Windows Installation Script for Voice Classification System
==========================================================

This script handles the installation of dependencies on Windows systems,
addressing common compilation issues and providing fallback options.
"""

import subprocess
import sys
import os
import platform
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors gracefully."""
    print(f"\n🔧 {description}...")
    print(f"Running: {command}")
    
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            check=True, 
            capture_output=True, 
            text=True
        )
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(f"Output: {result.stdout[:200]}...")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed")
        print(f"Error: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    print(f"🐍 Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor >= 8:
        print("✅ Python version is compatible")
        return True
    else:
        print("❌ Python 3.8+ is required")
        return False


def install_basic_packages():
    """Install basic packages first."""
    basic_packages = [
        "setuptools>=65.0.0",
        "wheel>=0.37.0",
        "pip>=23.0.0"
    ]
    
    for package in basic_packages:
        if not run_command(f"pip install --upgrade {package}", f"Installing {package}"):
            return False
    return True


def install_numpy_scipy():
    """Install numpy and scipy with Windows-specific handling."""
    print("\n📦 Installing numpy and scipy...")
    
    # Try to install from pre-built wheels first
    commands = [
        "pip install --only-binary=all numpy>=1.24.0,<1.27.0",
        "pip install --only-binary=all scipy>=1.10.0,<1.13.0"
    ]
    
    for cmd in commands:
        if not run_command(cmd, "Installing numerical packages"):
            # Fallback: try without binary-only restriction
            fallback_cmd = cmd.replace("--only-binary=all ", "")
            if not run_command(fallback_cmd, "Installing numerical packages (fallback)"):
                return False
    
    return True


def install_audio_packages():
    """Install audio processing packages."""
    print("\n🎵 Installing audio processing packages...")
    
    audio_packages = [
        "speechrecognition>=3.10.0,<4.0.0",
        "pyaudio>=0.2.11,<1.0.0"
    ]
    
    for package in audio_packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"⚠️ Warning: Failed to install {package}")
            print("This might be due to missing audio drivers or system dependencies.")
    
    return True


def install_ml_packages():
    """Install machine learning packages."""
    print("\n🧠 Installing machine learning packages...")
    
    ml_packages = [
        "torch>=2.0.0,<3.0.0",
        "transformers>=4.30.0,<5.0.0",
        "datasets>=2.12.0,<3.0.0",
        "accelerate>=0.20.0,<1.0.0",
        "tokenizers>=0.13.0,<1.0.0",
        "safetensors>=0.3.0,<1.0.0"
    ]
    
    for package in ml_packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            return False
    
    return True


def install_audio_processing():
    """Install audio processing libraries."""
    print("\n🎶 Installing audio processing libraries...")
    
    audio_libs = [
        "librosa>=0.10.0,<0.10.2",
        "soundfile>=0.12.0,<0.12.1",
        "ffmpeg-python>=0.2.0,<0.2.1"
    ]
    
    for lib in audio_libs:
        if not run_command(f"pip install {lib}", f"Installing {lib}"):
            print(f"⚠️ Warning: Failed to install {lib}")
    
    return True


def install_whisperx():
    """Install WhisperX with fallback options."""
    print("\n🎤 Installing WhisperX...")
    
    # Try different installation methods
    commands = [
        "pip install whisperx>=3.1.1,<4.0.0",
        "pip install --no-deps whisperx>=3.1.1,<4.0.0"
    ]
    
    for cmd in commands:
        if run_command(cmd, "Installing WhisperX"):
            return True
    
    print("❌ Failed to install WhisperX")
    print("You may need to install it manually or check for system dependencies.")
    return False


def install_utilities():
    """Install utility packages."""
    print("\n🛠️ Installing utility packages...")
    
    utilities = [
        "tqdm>=4.65.0,<5.0.0",
        "colorama>=0.4.6,<1.0.0"
    ]
    
    for util in utilities:
        run_command(f"pip install {util}", f"Installing {util}")
    
    return True


def verify_installation():
    """Verify that key packages are installed correctly."""
    print("\n🔍 Verifying installation...")
    
    test_imports = [
        ("torch", "PyTorch"),
        ("transformers", "Transformers"),
        ("speech_recognition", "Speech Recognition"),
        ("numpy", "NumPy"),
        ("scipy", "SciPy")
    ]
    
    failed_imports = []
    
    for module, name in test_imports:
        try:
            __import__(module)
            print(f"✅ {name} imported successfully")
        except ImportError as e:
            print(f"❌ {name} import failed: {e}")
            failed_imports.append(name)
    
    if failed_imports:
        print(f"\n⚠️ Warning: {len(failed_imports)} packages failed to import:")
        for package in failed_imports:
            print(f"  - {package}")
        return False
    else:
        print("\n🎉 All packages imported successfully!")
        return True


def main():
    """Main installation process."""
    print("🚀 Voice Classification System - Windows Installation")
    print("=" * 60)
    
    # Check system requirements
    print(f"🖥️ Platform: {platform.system()} {platform.release()}")
    
    if not check_python_version():
        sys.exit(1)
    
    # Installation steps
    steps = [
        ("Basic packages", install_basic_packages),
        ("NumPy and SciPy", install_numpy_scipy),
        ("Audio packages", install_audio_packages),
        ("ML packages", install_ml_packages),
        ("Audio processing", install_audio_processing),
        ("WhisperX", install_whisperx),
        ("Utilities", install_utilities)
    ]
    
    failed_steps = []
    
    for step_name, step_function in steps:
        print(f"\n📋 Step: {step_name}")
        if not step_function():
            failed_steps.append(step_name)
    
    # Verify installation
    verification_success = verify_installation()
    
    # Final report
    print("\n" + "=" * 60)
    print("📊 INSTALLATION REPORT")
    print("=" * 60)
    
    if failed_steps:
        print(f"⚠️ {len(failed_steps)} steps failed:")
        for step in failed_steps:
            print(f"  - {step}")
    else:
        print("✅ All installation steps completed")
    
    if verification_success:
        print("\n🎉 Installation completed successfully!")
        print("\n🚀 You can now run the voice classifier:")
        print("   python voice_classifier.py")
    else:
        print("\n⚠️ Installation completed with warnings.")
        print("Some packages may need manual installation.")
    
    return verification_success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


