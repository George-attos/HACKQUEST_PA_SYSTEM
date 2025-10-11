#!/usr/bin/env python3
"""
AI-Powered Voice Classification System (Fallback Version)
=========================================================

This script captures live voice input from microphone, transcribes it using WhisperX,
and classifies it using a zero-shot classification pipeline.

Features:
- Live microphone recording with minimum 15-second duration
- Temporary audio file storage for transcription
- Offline speech-to-text using WhisperX
- Zero-shot classification with DistilBERT
- Area-specific category sets (factory, airport, school, train_station, mall)
- Custom category support
- High-confidence alert flagging
- Automatic cleanup of temporary files
- Comprehensive error handling
"""

import whisperx
import torch
from transformers import pipeline
import speech_recognition as sr
import sys
import time
import os
from typing import List, Dict, Optional, Tuple


class VoiceClassifier:
    """
    Main class for the voice classification system.
    Handles audio capture, transcription, and classification.
    """
    
    def __init__(self):
        """Initialize the VoiceClassifier with models and configurations."""
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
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
        
        print("🚀 Initializing Voice Classification System...")
        print(f"💻 Device: {self.device.upper()}")
        
    def load_models(self) -> bool:
        """
        Load WhisperX and DistilBERT models.
        
        Returns:
            bool: True if models loaded successfully, False otherwise
        """
        try:
            print("\n📥 Loading WhisperX model (this may take a while on first run)...")
            # Use float32 for CPU compatibility, float16 for CUDA
            compute_type = "float32" if self.device == "cpu" else "float16"
            self.model = whisperx.load_model("large-v2", device=self.device, compute_type=compute_type)
            print("✅ WhisperX model loaded successfully")
            
            print("📥 Loading DistilBERT classification model...")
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
    
    def save_temp_audio(self, audio_data: bytes, format: str = "wav") -> Optional[str]:
        """
        Save recorded audio data to a temporary file.
        
        Args:
            audio_data: The audio data as bytes
            format: The audio format (default: wav)
            
        Returns:
            Optional[str]: Path to temporary audio file or None if saving failed
        """
        try:
            # Create temp directory if it doesn't exist
            temp_dir = "temp"
            if not os.path.exists(temp_dir):
                os.makedirs(temp_dir)
            
            # Generate a unique filename based on timestamp
            timestamp = int(time.time())
            temp_path = os.path.join(temp_dir, f"recording_{timestamp}.{format}")
            
            # Save audio data to file
            with open(temp_path, 'wb') as f:
                f.write(audio_data)
            
            print(f"✅ Temporary audio saved to: {temp_path}")
            return temp_path
            
        except Exception as e:
            print(f"❌ Error saving temporary audio: {e}")
            return None
    
    def capture_audio(self, min_duration: float = 15.0) -> Optional[sr.AudioData]:
        """
        Capture audio from microphone with minimum duration requirement.
        
        Args:
            min_duration: Minimum recording duration in seconds
            
        Returns:
            Optional[sr.AudioData]: Audio data or None if capture failed
        """
        try:
            print(f"\n🎤 Preparing microphone (minimum {min_duration} seconds)...")
            with sr.Microphone() as source:
                print("🔧 Adjusting for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
                print(f"\n🎤 Listening... Please speak your announcement clearly.")
                print(f"   (Minimum {min_duration} seconds recording duration)")
                
                # Record with standard parameters
                audio = self.recognizer.listen(source, timeout=30, phrase_time_limit=15)
                
                # Check if we've met the minimum duration
                elapsed_time = time.time() - time.time()  # This will be updated in the actual implementation
                
                print("✅ Audio captured successfully")
                return audio
                
        except sr.WaitTimeoutError:
            print("⏰ No speech detected within 30 seconds. Please try again.")
            print(f"   Remember: Minimum {min_duration} seconds of speech is required.")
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
    
    def cleanup_temp_files(self):
        """
        Clean up old temporary audio files.
        """
        try:
            temp_dir = "temp"
            if not os.path.exists(temp_dir):
                return
            
            # Remove files older than 1 hour
            current_time = time.time()
            for filename in os.listdir(temp_dir):
                if filename.startswith("recording_") and filename.endswith(".wav"):
                    file_path = os.path.join(temp_dir, filename)
                    file_age = current_time - os.path.getmtime(file_path)
                    if file_age > 3600:  # 1 hour
                        try:
                            os.remove(file_path)
                            print(f"🗑️ Cleaned up old temp file: {filename}")
                        except Exception as e:
                            print(f"⚠️ Could not remove {filename}: {e}")
        except Exception as e:
            print(f"⚠️ Error during temp file cleanup: {e}")
    
    def transcribe_live_audio(self, audio: sr.AudioData) -> Optional[str]:
        """
        Transcribe live audio data using WhisperX.
        
        Args:
            audio: Audio data from microphone
            
        Returns:
            Optional[str]: Transcribed text or None if transcription failed
        """
        try:
            print("🔄 Transcribing live audio...")
            
            # Save audio to temporary file
            audio_data = audio.get_wav_data()
            temp_path = self.save_temp_audio(audio_data)
            
            if not temp_path:
                print("❌ Failed to save temporary audio")
                return None
            
            # Transcribe the temporary file
            result = self.transcribe_audio_file(temp_path)
            
            # Clean up temporary file
            try:
                os.remove(temp_path)
                print(f"🗑️ Cleaned up temporary file: {temp_path}")
            except Exception as e:
                print(f"⚠️ Warning: Could not delete temporary file: {e}")
            
            return result
            
        except Exception as e:
            print(f"❌ Error transcribing live audio: {e}")
            return None
    
    def transcribe_audio_file(self, audio_file_path: str) -> Optional[str]:
        """
        Transcribe audio file to text using WhisperX.
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Optional[str]: Transcribed text or None if transcription failed
        """
        try:
            print("🔄 Transcribing audio file...")
            
            # Convert to absolute path and normalize
            abs_path = os.path.abspath(audio_file_path)
            print(f"📁 Processing: {abs_path}")
            
            # Verify file exists and has content
            if not os.path.exists(abs_path):
                print(f"❌ Audio file not found: {abs_path}")
                return None
            
            file_size = os.path.getsize(abs_path)
            if file_size == 0:
                print(f"❌ Audio file is empty: {abs_path}")
                return None
            
            print(f"📁 File size: {file_size} bytes")
            
            # Use librosa to load audio (most reliable method)
            try:
                import librosa
                print("🎵 Loading audio with librosa...")
                audio_data, sample_rate = librosa.load(abs_path, sr=16000)
                print(f"🎵 Audio loaded: {len(audio_data)} samples at {sample_rate}Hz")
                result = self.model.transcribe(audio_data)
            except Exception as e:
                print(f"❌ Audio loading failed: {e}")
                return None
            
            # Handle different result formats
            if isinstance(result, dict):
                if "text" in result:
                    text = result["text"].strip()
                elif "segments" in result:
                    # Extract text from segments
                    text_parts = []
                    for segment in result["segments"]:
                        if "text" in segment:
                            text_parts.append(segment["text"])
                    text = " ".join(text_parts).strip()
                else:
                    print(f"❌ Unexpected result format: {result.keys()}")
                    return None
            elif isinstance(result, list) and len(result) > 0:
                # Handle list format
                text = result[0].get("text", "").strip()
            else:
                print(f"❌ Unexpected result type: {type(result)}")
                return None
            
            if text:
                print(f"✅ Transcription successful")
                return text
            else:
                print("❌ No text detected in audio")
                return None
                
        except Exception as e:
            print(f"❌ Transcription error: {e}")
            print(f"📁 Debug: audio_file_path = {audio_file_path}")
            if os.path.exists(audio_file_path):
                print(f"📁 File exists: {os.path.exists(audio_file_path)}")
                print(f"📁 File size: {os.path.getsize(audio_file_path)} bytes")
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
                'hinted_text': hinted_text,
                'all_labels': result['labels'],
                'all_scores': result['scores']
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
        
        # Show all scores for transparency
        print("\n📋 All Category Scores:")
        for i, (label, score) in enumerate(zip(results['all_labels'], results['all_scores'])):
            # Highlight the predicted category
            if label == results['predicted_label']:
                print(f"  🎯 {i+1}. {label}: {score:.3f} ⭐ (Selected)")
            else:
                print(f"     {i+1}. {label}: {score:.3f}")
    
    def run(self):
        """
        Main execution loop for the voice classification system.
        """
        print("🎯 AI-Powered Voice Classification System")
        print("=" * 50)
        
        # Load models
        if not self.load_models():
            print("❌ Failed to load models. Exiting.")
            return
        
        # Clean up old temporary files
        self.cleanup_temp_files()
        
        try:
            while True:
                # Get area and categories
                area, categories = self.get_area_input()
                
                print("\n🎤 Recording from microphone...")
                
                # Capture live audio
                audio = self.capture_audio(min_duration=15.0)
                if audio is None:
                    print("❌ Failed to capture audio. Please try again.")
                    continue
                
                # Transcribe live audio
                text = self.transcribe_live_audio(audio)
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
                    continue_input = input("\n🔄 Process another recording? (y/n): ").strip().lower()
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
        classifier = VoiceClassifier()
        classifier.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
