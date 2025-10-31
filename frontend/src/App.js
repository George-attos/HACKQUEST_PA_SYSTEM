import { useState, useEffect, useRef } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import axios from "axios";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { toast } from "sonner";
import { Bell, Settings, Radio, Upload, Languages, Volume2, Smartphone } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;
const WS_URL = BACKEND_URL.replace(/^http/, 'ws');

const Dashboard = () => {
  const [announcements, setAnnouncements] = useState([]);
  const [preferences, setPreferences] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [textInput, setTextInput] = useState("");
  const wsRef = useRef(null);
  const userId = "demo-user";

  useEffect(() => {
    loadAnnouncements();
    loadPreferences();
    connectWebSocket();

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  const connectWebSocket = () => {
    const ws = new WebSocket(`${WS_URL}/api/ws`);

    ws.onopen = () => {
      console.log("WebSocket connected");
    };

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      if (message.type === "new_announcement") {
        setAnnouncements(prev => [message.data, ...prev]);
        showNotification(message.data);
      }
    };

    ws.onerror = (error) => {
      console.error("WebSocket error:", error);
    };

    ws.onclose = () => {
      console.log("WebSocket disconnected, reconnecting...");
      setTimeout(connectWebSocket, 3000);
    };

    wsRef.current = ws;
  };

  const showNotification = (announcement) => {
    if (!preferences) return;

    // Check if user wants this category
    if (!preferences.categories.includes(announcement.category)) return;

    const priorityColors = {
      High: "destructive",
      Medium: "default",
      Low: "secondary"
    };

    toast(announcement.text, {
      description: `${announcement.category} - ${announcement.priority} Priority`,
      duration: announcement.priority === "High" ? 10000 : 5000,
    });

    // Visual notification
    if (preferences.notification_mode.includes("visual")) {
      // Already handled by toast
    }

    // Haptic feedback (vibration)
    if (preferences.notification_mode.includes("haptic") && navigator.vibrate) {
      const pattern = announcement.priority === "High" ? [200, 100, 200] : [200];
      navigator.vibrate(pattern);
    }
  };

  const loadAnnouncements = async () => {
    try {
      const response = await axios.get(`${API}/announcements?limit=20`);
      setAnnouncements(response.data);
    } catch (error) {
      console.error("Error loading announcements:", error);
      toast.error("Failed to load announcements");
    }
  };

  const loadPreferences = async () => {
    try {
      const response = await axios.get(`${API}/preferences/${userId}`);
      setPreferences(response.data);
    } catch (error) {
      console.error("Error loading preferences:", error);
    }
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    setIsUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      await axios.post(`${API}/announcements/transcribe`, formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      toast.success("Audio transcribed and announcement created!");
      loadAnnouncements();
    } catch (error) {
      console.error("Error uploading audio:", error);
      toast.error("Failed to transcribe audio");
    } finally {
      setIsUploading(false);
    }
  };

  const handleTextSubmit = async () => {
    if (!textInput.trim()) return;

    try {
      await axios.post(`${API}/announcements/text`, { text: textInput, language: "en" });
      toast.success("Announcement created!");
      setTextInput("");
      loadAnnouncements();
    } catch (error) {
      console.error("Error creating announcement:", error);
      toast.error("Failed to create announcement");
    }
  };

  const updatePreferences = async (updates) => {
    try {
      const response = await axios.patch(`${API}/preferences/${userId}`, updates);
      setPreferences(response.data);
      toast.success("Preferences updated");
    } catch (error) {
      console.error("Error updating preferences:", error);
      toast.error("Failed to update preferences");
    }
  };

  const toggleNotificationMode = (mode) => {
    if (!preferences) return;
    const modes = preferences.notification_mode.includes(mode)
      ? preferences.notification_mode.filter(m => m !== mode)
      : [...preferences.notification_mode, mode];
    updatePreferences({ notification_mode: modes });
  };

  const toggleCategory = (category) => {
    if (!preferences) return;
    const categories = preferences.categories.includes(category)
      ? preferences.categories.filter(c => c !== category)
      : [...preferences.categories, category];
    updatePreferences({ categories });
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case "High": return "destructive";
      case "Medium": return "default";
      case "Low": return "secondary";
      default: return "default";
    }
  };

  const getCategoryIcon = (category) => {
    switch (category) {
      case "Emergency": return "🚨";
      case "Safety": return "⚠️";
      case "Schedule": return "📅";
      case "Informational": return "ℹ️";
      default: return "📢";
    }
  };

  return (
    <div className="min-h-screen" data-testid="dashboard">
      {/* Hero Section */}
      <div className="hero-section">
        <div className="hero-content">
          <div className="flex items-center gap-3 mb-4">
            <Radio className="w-12 h-12 text-emerald-400" data-testid="hero-icon" />
            <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold text-white" data-testid="main-heading">
              Silent Communicator
            </h1>
          </div>
          <p className="text-lg sm:text-xl text-slate-200 max-w-2xl" data-testid="hero-description">
            AI-powered real-time transcription and intelligent alerts for public announcements
          </p>
        </div>
      </div>

      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <Tabs defaultValue="live" className="w-full" data-testid="main-tabs">
          <TabsList className="grid w-full grid-cols-3 mb-8">
            <TabsTrigger value="live" data-testid="tab-live">
              <Bell className="w-4 h-4 mr-2" />
              Live Feed
            </TabsTrigger>
            <TabsTrigger value="create" data-testid="tab-create">
              <Upload className="w-4 h-4 mr-2" />
              Create Announcement
            </TabsTrigger>
            <TabsTrigger value="settings" data-testid="tab-settings">
              <Settings className="w-4 h-4 mr-2" />
              Settings
            </TabsTrigger>
          </TabsList>

          {/* Live Feed */}
          <TabsContent value="live" data-testid="live-feed-content">
            <div className="space-y-4">
              {announcements.length === 0 ? (
                <Card className="glass-card">
                  <CardContent className="pt-6 text-center text-slate-300">
                    <Radio className="w-16 h-16 mx-auto mb-4 opacity-50" />
                    <p data-testid="no-announcements">No announcements yet. Create one to get started!</p>
                  </CardContent>
                </Card>
              ) : (
                announcements.map((announcement) => (
                  <Card key={announcement.id} className="glass-card hover-lift" data-testid={`announcement-${announcement.id}`}>
                    <CardHeader>
                      <div className="flex items-start justify-between">
                        <div className="flex items-center gap-3">
                          <span className="text-3xl" data-testid={`category-icon-${announcement.id}`}>
                            {getCategoryIcon(announcement.category)}
                          </span>
                          <div>
                            <CardTitle className="text-xl text-white" data-testid={`announcement-title-${announcement.id}`}>
                              {announcement.category}
                            </CardTitle>
                            <CardDescription className="text-slate-400" data-testid={`announcement-time-${announcement.id}`}>
                              {new Date(announcement.timestamp).toLocaleString()}
                            </CardDescription>
                          </div>
                        </div>
                        <Badge variant={getPriorityColor(announcement.priority)} data-testid={`priority-badge-${announcement.id}`}>
                          {announcement.priority}
                        </Badge>
                      </div>
                    </CardHeader>
                    <CardContent>
                      <p className="text-lg mb-4 text-slate-100" data-testid={`announcement-text-${announcement.id}`}>{announcement.text}</p>
                      {announcement.translation && Object.keys(announcement.translation).length > 0 && (
                        <div className="mt-4 pt-4 border-t border-slate-700">
                          <p className="text-sm text-slate-400 mb-2 flex items-center gap-2">
                            <Languages className="w-4 h-4" />
                            Translations:
                          </p>
                          <div className="space-y-2">
                            {Object.entries(announcement.translation).map(([lang, text]) => (
                              <div key={lang} className="text-sm text-slate-200" data-testid={`translation-${lang}-${announcement.id}`}>
                                <span className="font-medium text-emerald-400">{lang.toUpperCase()}:</span> {text}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </CardContent>
                  </Card>
                ))
              )}
            </div>
          </TabsContent>

          {/* Create Announcement */}
          <TabsContent value="create" data-testid="create-announcement-content">
            <div className="grid md:grid-cols-2 gap-6">
              {/* Audio Upload */}
              <Card className="glass-card">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-white" data-testid="upload-audio-title">
                    <Volume2 className="w-5 h-5" />
                    Upload Audio
                  </CardTitle>
                  <CardDescription className="text-slate-400" data-testid="upload-audio-description">
                    Upload a PA announcement audio file for transcription
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="border-2 border-dashed border-slate-600 rounded-lg p-8 text-center hover:border-emerald-400 transition-colors">
                    <input
                      type="file"
                      accept="audio/*"
                      onChange={handleFileUpload}
                      className="hidden"
                      id="audio-upload"
                      data-testid="audio-file-input"
                      disabled={isUploading}
                    />
                    <label htmlFor="audio-upload" className="cursor-pointer" data-testid="upload-label">
                      <Upload className="w-12 h-12 mx-auto mb-4 text-emerald-400" />
                      <p className="text-lg mb-2 text-slate-100">
                        {isUploading ? "Transcribing..." : "Click to upload audio file"}
                      </p>
                      <p className="text-sm text-slate-400">Supports: MP3, WAV, M4A, WEBM</p>
                    </label>
                  </div>
                </CardContent>
              </Card>

              {/* Text Input */}
              <Card className="glass-card">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-white" data-testid="text-input-title">
                    <Bell className="w-5 h-5" />
                    Text Announcement
                  </CardTitle>
                  <CardDescription className="text-slate-400" data-testid="text-input-description">
                    Create an announcement from text
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <textarea
                    value={textInput}
                    onChange={(e) => setTextInput(e.target.value)}
                    placeholder="Enter announcement text..."
                    className="w-full h-32 px-4 py-3 bg-slate-800/50 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500 resize-none text-slate-100 placeholder-slate-400"
                    data-testid="text-announcement-input"
                  />
                  <Button
                    onClick={handleTextSubmit}
                    className="w-full mt-4 bg-emerald-600 hover:bg-emerald-700"
                    disabled={!textInput.trim()}
                    data-testid="submit-text-announcement-btn"
                  >
                    Create Announcement
                  </Button>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Settings */}
          <TabsContent value="settings" data-testid="settings-content">
            {preferences && (
              <div className="grid md:grid-cols-2 gap-6">
                {/* Notification Modes */}
                <Card className="glass-card">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-white" data-testid="notification-modes-title">
                      <Smartphone className="w-5 h-5" />
                      Notification Modes
                    </CardTitle>
                    <CardDescription className="text-slate-400" data-testid="notification-modes-description">
                      Choose how you want to receive alerts
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="flex items-center justify-between" data-testid="visual-mode-toggle">
                      <Label htmlFor="visual" className="text-slate-200">Visual (Popup)</Label>
                      <Switch
                        id="visual"
                        checked={preferences.notification_mode.includes("visual")}
                        onCheckedChange={() => toggleNotificationMode("visual")}
                        data-testid="visual-switch"
                      />
                    </div>
                    <div className="flex items-center justify-between" data-testid="haptic-mode-toggle">
                      <Label htmlFor="haptic" className="text-slate-200">Haptic (Vibration)</Label>
                      <Switch
                        id="haptic"
                        checked={preferences.notification_mode.includes("haptic")}
                        onCheckedChange={() => toggleNotificationMode("haptic")}
                        data-testid="haptic-switch"
                      />
                    </div>
                    <div className="flex items-center justify-between" data-testid="voice-mode-toggle">
                      <Label htmlFor="voice" className="text-slate-200">Voice (Audio)</Label>
                      <Switch
                        id="voice"
                        checked={preferences.notification_mode.includes("voice")}
                        onCheckedChange={() => toggleNotificationMode("voice")}
                        data-testid="voice-switch"
                      />
                    </div>
                  </CardContent>
                </Card>

                {/* Categories */}
                <Card className="glass-card">
                  <CardHeader>
                    <CardTitle className="text-white" data-testid="categories-title">Alert Categories</CardTitle>
                    <CardDescription className="text-slate-400" data-testid="categories-description">
                      Select which types of announcements to receive
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {["Emergency", "Safety", "Informational", "Schedule", "Routine"].map((category) => (
                      <div key={category} className="flex items-center justify-between" data-testid={`category-${category.toLowerCase()}-toggle`}>
                        <Label htmlFor={category} className="text-slate-200">{category}</Label>
                        <Switch
                          id={category}
                          checked={preferences.categories.includes(category)}
                          onCheckedChange={() => toggleCategory(category)}
                          data-testid={`category-${category.toLowerCase()}-switch`}
                        />
                      </div>
                    ))}
                  </CardContent>
                </Card>

                {/* Language */}
                <Card className="glass-card">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-white" data-testid="language-title">
                      <Languages className="w-5 h-5" />
                      Language Preference
                    </CardTitle>
                    <CardDescription className="text-slate-400" data-testid="language-description">
                      Choose your preferred language
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <select
                      value={preferences.language}
                      onChange={(e) => updatePreferences({ language: e.target.value })}
                      className="w-full px-4 py-2 bg-slate-800/50 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500 text-slate-100"
                      data-testid="language-select"
                    >
                      <option value="en">English</option>
                      <option value="hi">Hindi</option>
                      <option value="ml">Malayalam</option>
                    </select>
                  </CardContent>
                </Card>

                {/* Accessibility */}
                <Card className="glass-card">
                  <CardHeader>
                    <CardTitle className="text-white" data-testid="accessibility-title">Accessibility</CardTitle>
                    <CardDescription className="text-slate-400" data-testid="accessibility-description">
                      Customize display and feedback settings
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    <div>
                      <Label className="mb-2 block text-slate-200">Font Size: {preferences.font_size}</Label>
                      <select
                        value={preferences.font_size}
                        onChange={(e) => updatePreferences({ font_size: e.target.value })}
                        className="w-full px-4 py-2 bg-slate-800/50 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500 text-slate-100"
                        data-testid="font-size-select"
                      >
                        <option value="small">Small</option>
                        <option value="medium">Medium</option>
                        <option value="large">Large</option>
                      </select>
                    </div>
                    <div>
                      <Label className="mb-2 block text-slate-200">Vibration Strength: {preferences.vibration_strength}</Label>
                      <select
                        value={preferences.vibration_strength}
                        onChange={(e) => updatePreferences({ vibration_strength: e.target.value })}
                        className="w-full px-4 py-2 bg-slate-800/50 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-500 text-slate-100"
                        data-testid="vibration-strength-select"
                      >
                        <option value="light">Light</option>
                        <option value="medium">Medium</option>
                        <option value="strong">Strong</option>
                      </select>
                    </div>
                  </CardContent>
                </Card>
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Dashboard />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;