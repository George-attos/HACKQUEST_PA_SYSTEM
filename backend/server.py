from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect, UploadFile, File, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import json
from emergentintegrations.llm.chat import LlmChat, UserMessage
from emergentintegrations.llm.openai import OpenAISpeechToText

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# Models
class Announcement(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    category: str
    priority: str
    language: str
    translation: Optional[dict] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AnnouncementCreate(BaseModel):
    text: str
    language: Optional[str] = "en"

class UserPreferences(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    notification_mode: List[str] = ["visual"]
    categories: List[str] = ["Emergency", "Informational", "Routine"]
    language: str = "en"
    font_size: str = "medium"
    vibration_strength: str = "medium"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PreferencesCreate(BaseModel):
    user_id: str
    notification_mode: Optional[List[str]] = ["visual"]
    categories: Optional[List[str]] = ["Emergency", "Informational", "Routine"]
    language: Optional[str] = "en"
    font_size: Optional[str] = "medium"
    vibration_strength: Optional[str] = "medium"

class PreferencesUpdate(BaseModel):
    notification_mode: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    language: Optional[str] = None
    font_size: Optional[str] = None
    vibration_strength: Optional[str] = None

# AI Helper Functions
async def categorize_and_translate(text: str, target_language: str = "en") -> dict:
    """Use GPT-5 to categorize and optionally translate announcement"""
    api_key = os.getenv("EMERGENT_LLM_KEY")
    
    chat = LlmChat(
        api_key=api_key,
        session_id=str(uuid.uuid4()),
        system_message="""You are an AI assistant that analyzes public announcements.
        Categorize each announcement into one of: Emergency, Safety, Informational, Schedule, Routine.
        Determine priority: High, Medium, Low.
        If translation is needed, provide translations.
        Respond ONLY with valid JSON in this exact format:
        {
            "category": "Emergency",
            "priority": "High",
            "translation": {"hi": "translated text", "ml": "translated text"}
        }"""
    ).with_model("openai", "gpt-4o-mini")
    
    user_message = UserMessage(
        text=f"Analyze this announcement and translate to Hindi (hi) and Malayalam (ml): {text}"
    )
    
    response = await chat.send_message(user_message)
    
    try:
        result = json.loads(response)
        return result
    except:
        # Fallback if parsing fails
        return {
            "category": "Informational",
            "priority": "Medium",
            "translation": {}
        }

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Silent Communicator API"}

@api_router.post("/announcements/transcribe", response_model=Announcement)
async def transcribe_audio(file: UploadFile = File(...)):
    """Transcribe audio file and create announcement"""
    try:
        api_key = os.getenv("EMERGENT_LLM_KEY")
        stt = OpenAISpeechToText(api_key=api_key)
        
        # Read audio file
        audio_content = await file.read()
        
        # Create a temporary file-like object
        import io
        audio_file = io.BytesIO(audio_content)
        audio_file.name = file.filename
        
        # Transcribe
        response = await stt.transcribe(
            file=audio_file,
            model="whisper-1",
            response_format="json"
        )
        
        text = response.text
        
        # Categorize and translate
        analysis = await categorize_and_translate(text)
        
        # Create announcement
        announcement = Announcement(
            text=text,
            category=analysis.get("category", "Informational"),
            priority=analysis.get("priority", "Medium"),
            language="en",
            translation=analysis.get("translation", {})
        )
        
        # Save to database
        doc = announcement.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        await db.announcements.insert_one(doc)
        
        # Broadcast to all connected clients
        await manager.broadcast({
            "type": "new_announcement",
            "data": json.loads(announcement.model_dump_json())
        })
        
        return announcement
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/announcements/text", response_model=Announcement)
async def create_text_announcement(input: AnnouncementCreate):
    """Create announcement from text input"""
    try:
        # Categorize and translate
        analysis = await categorize_and_translate(input.text)
        
        # Create announcement
        announcement = Announcement(
            text=input.text,
            category=analysis.get("category", "Informational"),
            priority=analysis.get("priority", "Medium"),
            language=input.language or "en",
            translation=analysis.get("translation", {})
        )
        
        # Save to database
        doc = announcement.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        await db.announcements.insert_one(doc)
        
        # Broadcast to all connected clients
        await manager.broadcast({
            "type": "new_announcement",
            "data": json.loads(announcement.model_dump_json())
        })
        
        return announcement
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/announcements", response_model=List[Announcement])
async def get_announcements(limit: int = 50):
    """Get recent announcements"""
    announcements = await db.announcements.find({}, {"_id": 0}).sort("timestamp", -1).to_list(limit)
    
    for announcement in announcements:
        if isinstance(announcement['timestamp'], str):
            announcement['timestamp'] = datetime.fromisoformat(announcement['timestamp'])
    
    return announcements

@api_router.post("/preferences", response_model=UserPreferences)
async def create_preferences(input: PreferencesCreate):
    """Create or update user preferences"""
    # Check if preferences exist
    existing = await db.preferences.find_one({"user_id": input.user_id}, {"_id": 0})
    
    if existing:
        # Update existing
        update_data = {k: v for k, v in input.model_dump().items() if v is not None}
        await db.preferences.update_one(
            {"user_id": input.user_id},
            {"$set": update_data}
        )
        updated = await db.preferences.find_one({"user_id": input.user_id}, {"_id": 0})
        if isinstance(updated['timestamp'], str):
            updated['timestamp'] = datetime.fromisoformat(updated['timestamp'])
        return UserPreferences(**updated)
    else:
        # Create new
        preferences = UserPreferences(**input.model_dump())
        doc = preferences.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        await db.preferences.insert_one(doc)
        return preferences

@api_router.get("/preferences/{user_id}", response_model=UserPreferences)
async def get_preferences(user_id: str):
    """Get user preferences"""
    preferences = await db.preferences.find_one({"user_id": user_id}, {"_id": 0})
    
    if not preferences:
        # Return default preferences
        return UserPreferences(user_id=user_id)
    
    if isinstance(preferences['timestamp'], str):
        preferences['timestamp'] = datetime.fromisoformat(preferences['timestamp'])
    
    return UserPreferences(**preferences)

@api_router.patch("/preferences/{user_id}", response_model=UserPreferences)
async def update_preferences(user_id: str, input: PreferencesUpdate):
    """Update user preferences"""
    update_data = {k: v for k, v in input.model_dump().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    await db.preferences.update_one(
        {"user_id": user_id},
        {"$set": update_data}
    )
    
    updated = await db.preferences.find_one({"user_id": user_id}, {"_id": 0})
    
    if not updated:
        raise HTTPException(status_code=404, detail="Preferences not found")
    
    if isinstance(updated['timestamp'], str):
        updated['timestamp'] = datetime.fromisoformat(updated['timestamp'])
    
    return UserPreferences(**updated)

@api_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time announcements"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            # Echo back for testing
            await websocket.send_json({"type": "ping", "data": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Include the router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()