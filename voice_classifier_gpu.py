#!/usr/bin/env python3
"""
AI-Powered Voice Classification System (GPU-Optimized)
=====================================================

This script captures live voice input, transcribes it using WhisperX
(with full GPU acceleration if available), and classifies it using a
zero-shot classification pipeline (DistilBERT).

Features:
- GPU-accelerated WhisperX transcription
- Zero-shot classification with DistilBERT
- Area-specific and custom category support
- High-confidence alert flagging
- Robust error handling and clear CLI
"""

from pathlib import Path
from typing import Optional
import whisperx
import torch
import torch.cuda.amp as amp
from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer
import speech_recognition as sr
import sys
import os
import subprocess
import time
import numpy as np
from typing import List, Dict, Optional, Tuple


class VoiceClassifier:
    """
    Main class for the voice classification system.
    Handles audio capture, transcription, and classification with GPU optimization.
    """

    def __init__(self):
        """Initialize the VoiceClassifier with models and configurations."""
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        self.classifier = None
        self.recognizer = None
        self.tokenizer = None
        self.classifier_model = None
        self.scaler = amp.GradScaler() if self.device == "cuda" else None

        # Enable GPU optimization for PyTorch
        if self.device == "cuda":
            torch.backends.cudnn.benchmark = True
            torch.backends.cudnn.deterministic = False
            # Set optimal thread settings for GPU
            torch.set_num_threads(4)

        # Predefined categories per area
        self.CATEGORY_SETS = {
            "factory": ["Safety Alert", "Maintenance Update", "Shift Update", "General Info"],
            "airport": ["Flight Update", "Security Alert", "Emergency", "General Info"],
            "school": ["Emergency", "Class Update", "Event Info", "General Announcement"],
            "train_station": ["Train Update", "Emergency", "Security Alert", "General Info"],
            "mall": ["Emergency", "Promotional / Event Info", "Security Alert", "General Info"]
        }

        self.HIGH_CONFIDENCE_THRESHOLD = 0.85

        print("🚀 Initializing Voice Classification System (GPU-Optimized)...")
        print(f"💻 Device detected: {self.device.upper()}")
        if self.device == "cuda":
            print(f"🧠 GPU Name: {torch.cuda.get_device_name(0)}")
            print(f"🧠 GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
            print(f"🧠 CUDA Version: {torch.version.cuda}")

    def load_models(self) -> bool:
        """
        Load WhisperX and DistilBERT models with GPU optimization.
        
        Returns:
            bool: True if models loaded successfully, False otherwise
        """
        try:
            print("\n📥 Loading WhisperX model (GPU optimized)...")
            compute_type = "float16" if self.device == "cuda" else "float32"
            self.model = whisperx.load_model("large-v2", device=self.device, compute_type=compute_type)
            print("✅ WhisperX model loaded successfully")

            print("📥 Loading DistilBERT classification model...")
            # Load model and tokenizer separately for better GPU control
            if self.device == "cuda":
                model_name = "typeform/distilbert-base-uncased-mnli"
                self.classifier_model = AutoModelForSequenceClassification.from_pretrained(model_name).to(self.device)
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                # Use pipeline with our pre-loaded model for better GPU utilization
                self.classifier = pipeline(
                    "zero-shot-classification",
                    model=self.classifier_model,
                    tokenizer=self.tokenizer,
                    device=0  # Use GPU device 0
                )
            else:
                # Fallback to standard pipeline for CPU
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
    
    def get_audio_file(self) -> Optional[str]:
        """
        Get audio file path from user.
        
        Returns:
            Optional[str]: Path to audio file or None if cancelled
        """
        print("\n🎵 Audio File Input Options:")
        print("1. Enter path to audio file")
        print("2. Use files from 'audio_samples' folder")
        print("3. Cancel")
        
        while True:
            choice = input("\n📍 Choose option (1/2/3): ").strip()
            
            if choice == "1":
                file_path = input("📁 Enter full path to audio file: ").strip()
                if os.path.exists(file_path):
                    print(f"✅ Audio file found: {file_path}")
                    return file_path
                else:
                    print(f"❌ File not found: {file_path}")
                    continue
            
            elif choice == "2":
                audio_folder = "audio_samples"
                if not os.path.exists(audio_folder):
                    print(f"📁 Creating audio samples folder: {audio_folder}")
                    os.makedirs(audio_folder)
                    print(f"📝 Please add audio files (.wav, .mp3, .m4a) to the '{audio_folder}' folder")
                    print(f"📁 Full path: {os.path.abspath(audio_folder)}")
                    return None
                
                # List audio files in the folder
                audio_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.ogg']
                audio_files = []
                
                for file in os.listdir(audio_folder):
                    if any(file.lower().endswith(ext) for ext in audio_extensions):
                        audio_files.append(file)
                
                if not audio_files:
                    print(f"❌ No audio files found in '{audio_folder}' folder")
                    print(f"📝 Please add audio files (.wav, .mp3, .m4a) to the folder")
                    print(f"📁 Full path: {os.path.abspath(audio_folder)}")
                    return None
                
                print(f"\n🎵 Available audio files in '{audio_folder}':")
                for i, file in enumerate(audio_files, 1):
                    print(f"  {i}. {file}")
                
                while True:
                    try:
                        file_choice = input(f"\n📍 Choose file (1-{len(audio_files)}): ").strip()
                        file_index = int(file_choice) - 1
                        if 0 <= file_index < len(audio_files):
                            selected_file = audio_files[file_index]
                            file_path = os.path.join(audio_folder, selected_file)
                            print(f"✅ Selected: {file_path}")
                            return file_path
                        else:
                            print(f"❌ Please enter a number between 1 and {len(audio_files)}")
                    except ValueError:
                        print("❌ Please enter a valid number")
            
            elif choice == "3":
                return None
            
            else:
                print("❌ Please enter 1, 2, or 3")
    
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
    
    def transcribe_audio_file(self, audio_file_path: str) -> Optional[str]:
        """
        Transcribe audio file to text using WhisperX with GPU optimization.
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Optional[str]: Transcribed text or None if transcription failed
        """
        try:
            print("🔄 Transcribing audio file with GPU acceleration...")
            start_time = time.time()
            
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
                
                # GPU optimization for transcription
                if self.device == "cuda":
                    with torch.cuda.amp.autocast():
                        result = self.model.transcribe(audio_data)
                else:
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
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            if text:
                print(f"✅ Transcription successful in {processing_time:.2f} seconds")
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
        Classify transcribed text using zero-shot classification with GPU optimization.
        
        Args:
            text: Transcribed text
            area: Selected area
            categories: List of categories to classify against
            
        Returns:
            Optional[Dict]: Classification results or None if classification failed
        """
        try:
            print("🧠 Classifying text with GPU acceleration...")
            start_time = time.time()
            
            # Prepend area hint for better context
            hinted_text = f"This is a {area} announcement: {text}"
            
            # Perform zero-shot classification with GPU optimization
            if self.device == "cuda":
                with torch.cuda.amp.autocast():
                    result = self.classifier(hinted_text, candidate_labels=categories)
            else:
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
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            return {
                'predicted_label': predicted_label,
                'confidence': confidence,
                'alert_level': alert_level,
                'alert_emoji': alert_emoji,
                'original_text': text,
                'hinted_text': hinted_text,
                'all_labels': result['labels'],
                'all_scores': result['scores'],
                'processing_time': processing_time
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
        if 'processing_time' in results:
            print(f"⏱️ Processing Time   : {results['processing_time']:.2f} seconds")
        print("="*50)
        
        # Show all scores for transparency
        print("\n📋 All Category Scores:")
        for i, (label, score) in enumerate(zip(results['all_labels'], results['all_scores'])):
            # Highlight the predicted category
            if label == results['predicted_label']:
                print(f"  🎯 {i+1}. {label}: {score:.3f} ⭐ (Selected)")
            else:
                print(f"     {i+1}. {label}: {score:.3f}")
    
    def batch_process_audio_files(self, audio_files: List[str], area: str, categories: List[str]) -> None:
        """
        Process multiple audio files in batch for better GPU utilization.
        
        Args:
            audio_files: List of audio file paths
            area: Selected area
            categories: List of categories to classify against
        """
        if not audio_files:
            print("❌ No audio files provided for batch processing")
            return
        
        print(f"\n🔄 Batch processing {len(audio_files)} audio files...")
        
        for i, audio_file in enumerate(audio_files, 1):
            print(f"\n📂 Processing file {i}/{len(audio_files)}: {os.path.basename(audio_file)}")
            
            # Transcribe audio file
            text = self.transcribe_audio_file(audio_file)
            if text is None:
                print(f"❌ Failed to transcribe audio file: {audio_file}")
                continue
            
            print(f"\n📝 Transcribed Text: {text}")
            
            # Classify text
            results = self.classify_text(text, area, categories)
            if results is None:
                print(f"❌ Failed to classify text for file: {audio_file}")
                continue
            
            # Display results
            self.display_results(results)
    
    def run(self):
        """
        Main execution loop for the voice classification system.
        """
        print("🎯 AI-Powered Voice Classification System (GPU-Optimized)")
        print("=" * 50)
        
        # Load models
        if not self.load_models():
            print("❌ Failed to load models. Exiting.")
            return
        
        try:
            while True:
                # Get area and categories
                area, categories = self.get_area_input()
                
                # Get audio file
                audio_file_path = self.get_audio_file()
                if audio_file_path is None:
                    print("❌ No audio file selected. Please try again.")
                    continue
                
                # Transcribe audio file
                text = self.transcribe_audio_file(audio_file_path)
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
                    continue_input = input("\n🔄 Process another audio file? (y/n): ").strip().lower()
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
        # Check for CUDA availability
        if torch.cuda.is_available():
            print(f"🎮 CUDA is available! Using GPU: {torch.cuda.get_device_name(0)}")
            # Print GPU memory info
            print(f"🧠 Total GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
            print(f"🧠 Available GPU memory: {torch.cuda.memory_reserved(0) / 1024**3:.2f} GB")
        else:
            print("⚠️ CUDA is not available. Running in CPU mode.")
        
        classifier = VoiceClassifier()
        classifier.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
