#!/usr/bin/env python3
"""
AI-Powered Voice Classification System - Fallback Version
========================================================

This version works without WhisperX, using alternative speech-to-text methods.
Use this if WhisperX installation fails on Windows.
"""

import torch
from transformers import pipeline
import speech_recognition as sr
import sys
import time
import os
from typing import List, Dict, Optional, Tuple


class VoiceClassifierFallback:
    """
    Fallback version of VoiceClassifier that doesn't require WhisperX.
    Uses speech_recognition library with Google's speech-to-text API.
    """
    
    def __init__(self):
        """Initialize the VoiceClassifier with models and configurations."""
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.classifier = None
        self.recognizer = None
        
        # Predefined categories per area
        self.CATEGORY_SETS = {
            "factory": ["Safety Alert", "Maintenance Update", "Shift Update", "General Info"],
            "airport": ["Flight Update", "Security Alert", "Emergency", "General Info"],
            "school": ["Emergency", "Class Update", "Event Info", "General Announcement"],
            "train_station": ["Train Update", "Emergency", "Security Alert", "General Info"],
            "mall": ["Emergency", "Promotional / Event Info", "Security Alert", "General Info"]
        }
        
        self.HIGH_CONFIDENCE_THRESHOLD = 0.85
        
        print("🚀 Initializing Voice Classification System (Fallback Version)...")
        print(f"💻 Device: {self.device.upper()}")
        print("⚠️  Note: Using Google Speech-to-Text API (requires internet)")
        
    def load_models(self) -> bool:
        """
        Load DistilBERT model only (no WhisperX needed).
        
        Returns:
            bool: True if models loaded successfully, False otherwise
        """
        try:
            print("\n📥 Loading DistilBERT classification model...")
            self.classifier = pipeline(
                "zero-shot-classification", 
                model="typeform/distilbert-base-uncased-mnli"
            )
            print("✅ DistilBERT model loaded successfully")
            
            print("📥 Initializing speech recognition...")
            self.recognizer = sr.Recognizer()
            print("✅ Speech recognition initialized")
            
            return True
            
        except Exception as e:
            print(f"❌ Error loading models: {e}")
            return False
    
    def get_area_input(self) -> Tuple[str, List[str]]:
        """
        Get area selection and custom categories from user.
        
        Returns:
            Tuple[str, List[str]]: (area, categories)
        """
        print("\n🏢 Available areas:")
        for i, area in enumerate(self.CATEGORY_SETS.keys(), 1):
            print(f"  {i}. {area}")
        
        while True:
            area = input("\n📍 Enter area name: ").strip().lower()
            if area in self.CATEGORY_SETS:
                break
            print("❌ Invalid area. Please choose from the list above.")
        
        categories = self.CATEGORY_SETS[area].copy()
        print(f"\n📋 Default categories for {area}: {categories}")
        
        # Allow custom categories
        while True:
            custom_input = input("\n➕ Add custom categories? (y/n): ").strip().lower()
            if custom_input in ['y', 'yes']:
                custom_labels = input("📝 Enter custom categories (comma-separated): ").strip()
                if custom_labels:
                    new_categories = [label.strip() for label in custom_labels.split(',')]
                    categories.extend(new_categories)
                    print(f"✅ Added categories: {new_categories}")
                    break
            elif custom_input in ['n', 'no']:
                break
            else:
                print("❌ Please enter 'y' or 'n'")
        
        print(f"\n🎯 Final categories: {categories}")
        return area, categories
    
    def capture_audio(self) -> Optional[sr.AudioData]:
        """
        Capture audio from microphone with error handling.
        
        Returns:
            Optional[sr.AudioData]: Audio data or None if capture failed
        """
        try:
            print("\n🎤 Preparing microphone...")
            with sr.Microphone() as source:
                print("🔧 Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
                print("\n🎤 Listening... Please speak your announcement clearly.")
                print("   (Speak now - I'll stop listening after you pause)")
                
                # Listen for audio with timeout
                audio = self.recognizer.listen(source, timeout=30, phrase_time_limit=15)
                print("✅ Audio captured successfully")
                return audio
                
        except sr.WaitTimeoutError:
            print("⏰ No speech detected within 30 seconds. Please try again.")
            return None
        except sr.UnknownValueError:
            print("❌ Could not understand audio. Please try again.")
            return None
        except sr.RequestError as e:
            print(f"❌ Microphone error: {e}")
            return None
        except Exception as e:
            print(f"❌ Unexpected error during audio capture: {e}")
            return None
    
    def transcribe_audio(self, audio: sr.AudioData) -> Optional[str]:
        """
        Transcribe audio to text using Google Speech Recognition.
        
        Args:
            audio: Audio data from microphone
            
        Returns:
            Optional[str]: Transcribed text or None if transcription failed
        """
        try:
            print("🔄 Transcribing audio using Google Speech Recognition...")
            
            # Try Google Speech Recognition first
            try:
                text = self.recognizer.recognize_google(audio)
                print("✅ Transcription successful")
                return text.strip()
            except sr.UnknownValueError:
                print("❌ Google Speech Recognition could not understand audio")
                return None
            except sr.RequestError as e:
                print(f"❌ Could not request results from Google Speech Recognition service: {e}")
                
                # Fallback to offline recognition if available
                print("🔄 Trying offline recognition...")
                try:
                    text = self.recognizer.recognize_sphinx(audio)
                    print("✅ Offline transcription successful")
                    return text.strip()
                except sr.UnknownValueError:
                    print("❌ Offline recognition could not understand audio")
                    return None
                except sr.RequestError:
                    print("❌ Offline recognition not available")
                    return None
                
        except Exception as e:
            print(f"❌ Transcription error: {e}")
            return None
    
    def classify_text(self, text: str, area: str, categories: List[str]) -> Optional[Dict]:
        """
        Classify transcribed text using zero-shot classification.
        
        Args:
            text: Transcribed text
            area: Selected area
            categories: List of categories to classify against
            
        Returns:
            Optional[Dict]: Classification results or None if classification failed
        """
        try:
            print("🧠 Classifying text...")
            
            # Prepend area hint for better context
            hinted_text = f"This is a {area} announcement: {text}"
            
            # Perform zero-shot classification
            result = self.classifier(hinted_text, candidate_labels=categories)
            
            predicted_label = result['labels'][0]
            confidence = result['scores'][0]
            
            # Determine alert level
            if confidence >= self.HIGH_CONFIDENCE_THRESHOLD:
                alert_level = "HIGH PRIORITY"
                alert_emoji = "🚨"
            else:
                alert_level = "Normal"
                alert_emoji = "ℹ️"
            
            return {
                'predicted_label': predicted_label,
                'confidence': confidence,
                'alert_level': alert_level,
                'alert_emoji': alert_emoji,
                'original_text': text,
                'hinted_text': hinted_text
            }
            
        except Exception as e:
            print(f"❌ Classification error: {e}")
            return None
    
    def display_results(self, results: Dict):
        """
        Display classification results in a formatted way.
        
        Args:
            results: Classification results dictionary
        """
        print("\n" + "="*50)
        print("📊 CLASSIFICATION RESULTS")
        print("="*50)
        print(f"📝 Original Text     : {results['original_text']}")
        print(f"🎯 Predicted Category: {results['predicted_label']}")
        print(f"📈 Confidence Score  : {results['confidence']:.2f}")
        print(f"⚡ Alert Level       : {results['alert_emoji']} {results['alert_level']}")
        print("="*50)
    
    def run(self):
        """
        Main execution loop for the voice classification system.
        """
        print("🎯 AI-Powered Voice Classification System (Fallback Version)")
        print("=" * 60)
        
        # Load models
        if not self.load_models():
            print("❌ Failed to load models. Exiting.")
            return
        
        try:
            while True:
                # Get area and categories
                area, categories = self.get_area_input()
                
                # Capture audio
                audio = self.capture_audio()
                if audio is None:
                    print("❌ Failed to capture audio. Please try again.")
                    continue
                
                # Transcribe audio
                text = self.transcribe_audio(audio)
                if text is None:
                    print("❌ Failed to transcribe audio. Please try again.")
                    continue
                
                print(f"\n📝 Transcribed Text: {text}")
                
                # Classify text
                results = self.classify_text(text, area, categories)
                if results is None:
                    print("❌ Failed to classify text. Please try again.")
                    continue
                
                # Display results
                self.display_results(results)
                
                # Ask if user wants to continue
                while True:
                    continue_input = input("\n🔄 Process another announcement? (y/n): ").strip().lower()
                    if continue_input in ['y', 'yes']:
                        break
                    elif continue_input in ['n', 'no']:
                        print("👋 Thank you for using the Voice Classification System!")
                        return
                    else:
                        print("❌ Please enter 'y' or 'n'")
                        
        except KeyboardInterrupt:
            print("\n\n👋 System interrupted by user. Goodbye!")
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            print("Please restart the application.")


def main():
    """Main entry point for the application."""
    try:
        classifier = VoiceClassifierFallback()
        classifier.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

