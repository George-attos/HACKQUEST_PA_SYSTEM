#!/usr/bin/env python3
"""
FastAPI Backend for PA Filtering System
=======================================

This FastAPI server bridges the React frontend with the Python voice classification system.
It handles area selection, category management, and real-time voice processing.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys

# Import the voice classifier
from voice_classifier_gpu import VoiceClassifier

app = FastAPI(title="PA Filtering System API", version="1.0.0")

# Configure CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global voice classifier instance
classifier = None

class AreaRequest(BaseModel):
    area: str

class CategoryResponse(BaseModel):
    area: str
    categories: List[str]

class VoiceProcessingRequest(BaseModel):
    area: str
    categories: List[str]
    user_preferences: Optional[Dict] = None

class VoiceProcessingResponse(BaseModel):
    success: bool
    transcribed_text: Optional[str] = None
    predicted_category: Optional[str] = None
    confidence: Optional[float] = None
    alert_level: Optional[str] = None
    processing_time: Optional[float] = None
    error_message: Optional[str] = None

class UserPreferences(BaseModel):
    area: str
    phrases: List[Dict]
    delivery: Dict
    simplify: bool

@app.on_event("startup")
async def startup_event():
    """Initialize the voice classifier on startup."""
    global classifier
    try:
        print("🚀 Initializing Voice Classification System...")
        classifier = VoiceClassifier()
        if classifier.load_models():
            print("✅ Voice classifier initialized successfully")
        else:
            print("❌ Failed to initialize voice classifier")
    except Exception as e:
        print(f"❌ Error initializing voice classifier: {e}")

@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "PA Filtering System API is running", "status": "healthy"}

@app.get("/areas")
async def get_areas():
    """Get available areas and their default categories."""
    if classifier is None:
        raise HTTPException(status_code=500, detail="Voice classifier not initialized")
    
    return {
        "areas": list(classifier.CATEGORY_SETS.keys()),
        "category_sets": classifier.CATEGORY_SETS
    }

@app.post("/areas/{area}/categories", response_model=CategoryResponse)
async def get_categories_for_area(area: str):
    """Get categories for a specific area."""
    if classifier is None:
        raise HTTPException(status_code=500, detail="Voice classifier not initialized")
    
    if area not in classifier.CATEGORY_SETS:
        raise HTTPException(status_code=400, detail=f"Invalid area: {area}")
    
    return CategoryResponse(
        area=area,
        categories=classifier.CATEGORY_SETS[area]
    )

@app.post("/voice/process", response_model=VoiceProcessingResponse)
async def process_voice(request: VoiceProcessingRequest):
    """Process voice input and return classification results."""
    if classifier is None:
        raise HTTPException(status_code=500, detail="Voice classifier not initialized")
    
    try:
        print(f"🎤 Processing voice for area: {request.area}")
        print(f"📋 Categories: {request.categories}")
        
        # Use the microphone input method
        text = classifier.transcribe_microphone_input()
        
        if text is None:
            return VoiceProcessingResponse(
                success=False,
                error_message="Failed to transcribe audio. Please try again."
            )
        
        # Classify the text
        results = classifier.classify_text(text, request.area, request.categories)
        
        if results is None:
            return VoiceProcessingResponse(
                success=False,
                error_message="Failed to classify text. Please try again."
            )
        
        return VoiceProcessingResponse(
            success=True,
            transcribed_text=results['original_text'],
            predicted_category=results['predicted_label'],
            confidence=results['confidence'],
            alert_level=results['alert_level'],
            processing_time=results.get('processing_time', 0.0)
        )
        
    except Exception as e:
        print(f"❌ Error processing voice: {e}")
        return VoiceProcessingResponse(
            success=False,
            error_message=f"Error processing voice: {str(e)}"
        )

@app.post("/preferences/save")
async def save_user_preferences(preferences: UserPreferences):
    """Save user preferences to local storage."""
    try:
        # In a real application, you'd save to a database
        # For now, we'll just return success
        print(f"💾 Saving preferences for area: {preferences.area}")
        print(f"📋 Phrases: {len(preferences.phrases)} items")
        print(f"⚙️ Delivery settings: {preferences.delivery}")
        print(f"✨ Simplify: {preferences.simplify}")
        
        return {
            "success": True,
            "message": "Preferences saved successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving preferences: {str(e)}")

@app.get("/preferences/{area}")
async def get_user_preferences(area: str):
    """Get user preferences for a specific area."""
    # In a real application, you'd fetch from a database
    # For now, return default preferences
    if area not in classifier.CATEGORY_SETS:
        raise HTTPException(status_code=400, detail=f"Invalid area: {area}")
    
    default_phrases = [
        {"id": f"{area}-{i}", "text": category, "enabled": True}
        for i, category in enumerate(classifier.CATEGORY_SETS[area])
    ]
    
    return {
        "area": area,
        "phrases": default_phrases,
        "delivery": {
            "visual": True,
            "flash": False,
            "vibration": True,
            "notification": True,
            "voice": False
        },
        "simplify": True
    }

@app.get("/status")
async def get_system_status():
    """Get system status and capabilities."""
    return {
        "voice_classifier_ready": classifier is not None,
        "available_areas": list(classifier.CATEGORY_SETS.keys()) if classifier else [],
        "device": classifier.device if classifier else "unknown",
        "high_confidence_threshold": classifier.HIGH_CONFIDENCE_THRESHOLD if classifier else 0.85
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting PA Filtering System API Server...")
    print("📡 Frontend should connect to: http://localhost:8000")
    print("🌐 API Documentation: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
