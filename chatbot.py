"""
==============================================================================
💖 AI COMPANION & ULTRA-FAST CHATBOT 💖
Personas: 🌸 SRAVANI (Loving GF) & 💙 TONY (Caring BF)
==============================================================================
Features:
  1. Persona Transformation:
     - For Boys: SRAVANI (Sweet, witty, loving, romantic Girlfriend 🌸)
     - For Girls: TONY (Caring, charming, romantic, protective Boyfriend 💙)
  2. Ultra-Fast, Concise & Highly Accurate Replies:
     - Snappy, sweet, natural texting (2-4 sentences for casual chat)
     - Precise, clear answers for knowledge, math, science, and coding
     - Instant auto-failover across Gemini Flash-Lite, 3.6 Flash, and Preview models
  3. Interactive Button Animations & High-Contrast Visual Styling:
     - Smooth hover highlight & click-down push feedback
     - High-contrast, crystal-clear typography & 100% visible emojis
  4. Rich Quick Action Ribbon & Full-Color Emoji Reaction Bar:
     - 9 Colorful Action/Mood buttons (Love, Hug, Date, Compliment, Motivate, etc.)
     - 16 High-visibility Emoji buttons (💖, 😍, 🥰, 🥺, 😘, 🌹, 🍫, 🧸, 🍰, ✨, 🔥, 🎉...)
  5. Image Sending & AI Vision Recognition:
     - Attach & send photos (PNG, JPG, WEBP, GIF, BMP)
     - Thumbnail preview tray & inline image rendering in chat history
     - Multimodal Gemini / GPT-4o vision analysis so Sravani & Tony see your pics!
  6. Smooth Typewriter UI & Animated Pulsing Typing Indicator (● ● ●).
  7. Built-in .env Manager & SQLite Database with Auto-Migration.
==============================================================================
"""

import os
import sys
import io
import re
import json
import time
import base64
import sqlite3
import hashlib
import urllib.request
import urllib.parse
import urllib.error
import threading
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog

# Optional Pillow support for superior image loading & thumbnailing
try:
    from PIL import Image as PILImage, ImageTk as PILImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# Optional pyttsx3 Text-to-Speech support for natural voice messages
try:
    import pyttsx3
    HAS_TTS = True
except ImportError:
    HAS_TTS = False


# ==============================================================================
# 📂 1. CONFIGURATION & .ENV MANAGER
# ==============================================================================

ENV_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
DB_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chatbot_users.db")


def load_env():
    """Loads key-value pairs from .env into os.environ."""
    config = {
        "GEMINI_API_KEY": "",
        "OPENAI_API_KEY": "",
        "DEFAULT_PROVIDER": "gemini",
        "GEMINI_MODEL": "gemini-flash-lite-latest",
        "OPENAI_MODEL": "gpt-4o-mini",
        "ENABLE_WEB_SEARCH": "false",
        "ENABLE_VOICE": "true"
    }
    if os.path.exists(ENV_FILE_PATH):
        try:
            with open(ENV_FILE_PATH, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        key = k.strip()
                        val = v.strip().strip("'\"")
                        config[key] = val
                        os.environ[key] = val
        except Exception as e:
            print(f"Warning reading .env: {e}")
    return config


def save_env(config_dict):
    """Saves updated key-value pairs back to .env file."""
    for k, v in config_dict.items():
        os.environ[k] = str(v)
    try:
        lines = [
            "# ==============================================================================",
            "# 🤖 AI Chatbot Configuration (.env)",
            "# ==============================================================================",
            f"GEMINI_API_KEY={config_dict.get('GEMINI_API_KEY', '')}",
            f"OPENAI_API_KEY={config_dict.get('OPENAI_API_KEY', '')}",
            f"DEFAULT_PROVIDER={config_dict.get('DEFAULT_PROVIDER', 'gemini')}",
            f"GEMINI_MODEL={config_dict.get('GEMINI_MODEL', 'gemini-flash-lite-latest')}",
            f"OPENAI_MODEL={config_dict.get('OPENAI_MODEL', 'gpt-4o-mini')}",
            f"ENABLE_WEB_SEARCH={config_dict.get('ENABLE_WEB_SEARCH', 'false')}",
            f"ENABLE_VOICE={config_dict.get('ENABLE_VOICE', 'true')}",
            ""
        ]
        with open(ENV_FILE_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return True
    except Exception as e:
        print(f"Error saving .env: {e}")
        return False


APP_CONFIG = load_env()


# ==============================================================================
# 🗄️ 2. DATABASE & PERSISTENCE (SQLite with Image Support)
# ==============================================================================

class Database:
    @staticmethod
    def get_connection():
        return sqlite3.connect(DB_FILE_PATH)

    @classmethod
    def init_db(cls):
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    gender TEXT NOT NULL,
                    display_name TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    role TEXT NOT NULL,
                    message TEXT NOT NULL,
                    image_data TEXT,
                    provider TEXT,
                    model TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            try:
                cursor.execute("ALTER TABLE chat_history ADD COLUMN image_data TEXT")
            except Exception:
                pass
            conn.commit()

    @classmethod
    def hash_password(cls, password: str, salt: str = None):
        if not salt:
            salt = hashlib.sha256(os.urandom(32)).hexdigest()[:16]
        salted = (password + salt).encode('utf-8')
        hashed = hashlib.sha256(salted).hexdigest()
        return hashed, salt

    @classmethod
    def register_user(cls, username, password, gender, display_name=""):
        username = username.strip().lower()
        if not username or not password or not gender:
            return False, "Username, password, and gender are required."
        if len(username) < 3:
            return False, "Username must be at least 3 characters."
        if len(password) < 4:
            return False, "Password must be at least 4 characters."

        pwd_hash, salt = cls.hash_password(password)
        name = display_name.strip() if display_name.strip() else username.capitalize()

        try:
            with cls.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO users (username, password_hash, salt, gender, display_name)
                    VALUES (?, ?, ?, ?, ?)
                """, (username, pwd_hash, salt, gender, name))
                conn.commit()
            return True, "Registration successful! You can now log in."
        except sqlite3.IntegrityError:
            return False, "Username already exists. Please choose another."
        except Exception as e:
            return False, f"Database error: {e}"

    @classmethod
    def authenticate_user(cls, username, password):
        username = username.strip().lower()
        try:
            with cls.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, username, password_hash, salt, gender, display_name FROM users WHERE username = ?", (username,))
                row = cursor.fetchone()
                if not row:
                    return False, "User not found. Please register first."
                
                user_id, uname, stored_hash, salt, gender, display_name = row
                calc_hash, _ = cls.hash_password(password, salt)
                if calc_hash == stored_hash:
                    user_data = {
                        "id": user_id,
                        "username": uname,
                        "gender": gender,
                        "display_name": display_name or uname.capitalize()
                    }
                    return True, user_data
                else:
                    return False, "Incorrect password."
        except Exception as e:
            return False, f"Auth error: {e}"

    @classmethod
    def save_message(cls, username, role, message, provider, model, image_data=None):
        try:
            with cls.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO chat_history (username, role, message, image_data, provider, model)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (username, role, message, image_data, provider, model))
                conn.commit()
        except Exception as e:
            print(f"Error saving chat: {e}")

    @classmethod
    def get_chat_history(cls, username, limit=30):
        try:
            with cls.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT role, message, timestamp, image_data FROM chat_history
                    WHERE username = ?
                    ORDER BY id DESC LIMIT ?
                """, (username, limit))
                rows = cursor.fetchall()
                return list(reversed(rows))
        except Exception as e:
            print(f"Error getting history: {e}")
            return []

    @classmethod
    def clear_chat_history(cls, username):
        try:
            with cls.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM chat_history WHERE username = ?", (username,))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error clearing history: {e}")
            return False


# ==============================================================================
# 🌐 3. SMART WEB INFORMATION GATHERER (ZERO DELAY)
# ==============================================================================

class WebSearcher:
    FACT_TRIGGERS = (
        "search", "who is", "what is", "where is", "when did", "weather",
        "news", "price of", "latest", "score", "how to", "tell me about",
        "current", "today's", "stock", "definition", "who won"
    )

    @classmethod
    def should_search(cls, query: str, user_toggle: bool) -> bool:
        if not user_toggle or not query:
            return False
        q = query.strip().lower()
        if q.startswith("/search") or q.startswith("search:"):
            return True
        if len(q.split()) <= 3 and not any(t in q for t in ("who", "what", "weather", "news")):
            return False
        return any(trigger in q for trigger in cls.FACT_TRIGGERS)

    @staticmethod
    def search(query: str, max_chars: int = 600) -> str:
        q = query.replace("/search", "").replace("search:", "").strip()
        if not q:
            return ""
        encoded = urllib.parse.quote_plus(q)
        url = f"https://api.duckduckgo.com/?q={encoded}&format=json&no_html=1&skip_disambig=1"

        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=2.5) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode("utf-8"))
                    results = []
                    if data.get("AbstractText"):
                        results.append(f"Fact: {data.get('AbstractText')}")
                    related = data.get("RelatedTopics", [])
                    for item in related[:2]:
                        if isinstance(item, dict) and item.get("Text"):
                            results.append(f"• {item['Text']}")
                    if results:
                        return "\n".join(results)[:max_chars]
        except Exception:
            pass
        return ""


# ==============================================================================
# 🔊 4. TEXT-TO-SPEECH VOICE ENGINE (FEMALE FOR SRAVANI / MALE FOR TONY)
# ==============================================================================

class VoiceEngine:
    """High-quality Text-to-Speech engine supporting female voice for Sravani and male voice for Tony."""
    _lock = threading.Lock()
    _is_speaking = False
    _current_engine = None

    @classmethod
    def clean_for_speech(cls, text: str) -> str:
        """Removes emojis, markdown, and action brackets so speech sounds natural."""
        if not text:
            return ""
        # Remove unicode emojis
        t = re.sub(r'[\U00010000-\U0010ffff]', '', text)
        t = re.sub(r'[🌸💙💖😍🥰🥺😘🌹🍫🧸🍰✨🔥🎉💌💫🌈🚀🧮🧠☕🤗🎯😄🖼️📷⚙️🗑️🚪🔑●○]', '', t)
        # Remove action descriptions like *smiles sweetly*, (laughs warmly), [whispers]
        t = re.sub(r'\*.*?\*', '', t)
        t = re.sub(r'\(.*?\)', '', t)
        t = re.sub(r'\[.*?\]', '', t)
        # Remove markdown symbols
        t = re.sub(r'[`#_~*]', '', t)
        # Clean extra whitespace
        t = re.sub(r'\s+', ' ', t).strip()
        return t

    @classmethod
    def speak_async(cls, text: str, is_female: bool = True, on_start=None, on_end=None):
        if not HAS_TTS:
            return

        cleaned_text = cls.clean_for_speech(text)
        if not cleaned_text:
            return

        cls.stop()

        def _worker():
            with cls._lock:
                try:
                    cls._is_speaking = True
                    if on_start:
                        on_start()

                    engine = pyttsx3.init()
                    cls._current_engine = engine
                    voices = engine.getProperty("voices")
                    chosen_voice = None

                    # Locate female voice (Zira/Hazel/etc.) or male voice (David/etc.)
                    for v in voices:
                        v_name = v.name.lower()
                        v_id = str(v.id).lower()
                        v_gender = str(getattr(v, "gender", "")).lower()
                        if is_female and ("zira" in v_name or "female" in v_gender or "zira" in v_id):
                            chosen_voice = v.id
                            break
                        elif not is_female and ("david" in v_name or "male" in v_gender or "david" in v_id):
                            chosen_voice = v.id
                            break

                    if chosen_voice:
                        engine.setProperty("voice", chosen_voice)
                    elif voices:
                        engine.setProperty("voice", voices[1].id if is_female and len(voices) > 1 else voices[0].id)

                    engine.setProperty("rate", 165)
                    engine.setProperty("volume", 1.0)

                    engine.say(cleaned_text)
                    engine.runAndWait()
                except Exception as e:
                    print(f"TTS Speech error: {e}")
                finally:
                    cls._is_speaking = False
                    cls._current_engine = None
                    if on_end:
                        on_end()

        threading.Thread(target=_worker, daemon=True).start()

    @classmethod
    def stop(cls):
        try:
            if cls._current_engine:
                cls._current_engine.stop()
        except Exception:
            pass
        cls._is_speaking = False


# ==============================================================================
# 🎨 5. AI IMAGE GENERATION ENGINE (FLUX / SDXL / DALL-E)
# ==============================================================================

class ImageGenerator:
    """High-quality AI Image Generation engine supporting instant FLUX/SDXL and DALL-E."""

    IMAGE_PATTERNS = [
        r'\b(?:generate|create|make|draw|paint|show|render)\s+(?:me\s+)?(?:an?\s+)?(?:image|picture|photo|painting|drawing|art|pic|wallpaper)\b',
        r'\b(?:draw|paint|sketch|illustrate)\s+(?:me\s+)?(?:a|an|the)?\s+',
        r'/(?:image|draw|imagine|paint|art)\b',
        r'\b(?:image|photo|picture|pic)\s+(?:generate|create|kavali|chey|cheyyi|veyyi|chupinchu)\b',
        r'\b(?:draw\s+chey|paint\s+chey|photo\s+vei|picture\s+vei)\b',
    ]

    @classmethod
    def is_image_request(cls, text: str) -> bool:
        if not text:
            return False
        q = text.strip()
        if q.startswith(("/image", "/draw", "/imagine", "/paint")):
            return True
        return any(re.search(p, q, re.IGNORECASE) for p in cls.IMAGE_PATTERNS)

    @classmethod
    def extract_prompt(cls, text: str) -> str:
        """Extracts and cleans the image description from user input."""
        q = text.strip()
        for prefix in ("/image", "/draw", "/imagine", "/paint", "image:", "draw:"):
            if q.lower().startswith(prefix):
                q = q[len(prefix):].strip()
                break

        patterns = [
            r'^(?:please\s+)?(?:can\s+you\s+)?(?:generate|create|draw|paint|make|show|render)\s+(?:me\s+)?(?:an?\s+)?(?:image|picture|photo|painting|drawing|art|pic|wallpaper)?\s*(?:of|about|for)?\s*',
            r'^(?:please\s+)?(?:draw|paint|sketch|illustrate)\s+(?:me\s+)?(?:an?\s+)?',
            r'^(?:image|photo|picture|pic)\s+(?:generate|create|chey|cheyyi|veyyi)\s*(?:of)?\s*',
            r'(?:image|photo|picture|pic)\s+(?:generate|create|chey|cheyyi|veyyi|kavali|chupinchu)\s*$'
        ]
        for pat in patterns:
            q = re.sub(pat, '', q, flags=re.IGNORECASE).strip()

        if not q:
            q = "a beautiful romantic scenery with flowers and sunset, anime digital art"

        return q

    @classmethod
    def generate(cls, prompt_text: str, openai_key: str = "") -> dict:
        """
        Generates an image via Pollinations AI (FLUX) or OpenAI DALL-E.
        Returns dict with keys: success, b64, raw_bytes, prompt, mime, error.
        """
        prompt = cls.extract_prompt(prompt_text)
        enriched = f"{prompt}, high quality, beautiful composition, vivid colors, masterpiece"

        # 1. Try Pollinations.ai (Free, instant, FLUX-powered)
        try:
            seed = int(time.time() * 1000) % 1000000
            encoded = urllib.parse.quote(enriched)
            url = f"https://image.pollinations.ai/prompt/{encoded}?width=512&height=512&seed={seed}&nologo=true"

            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            with urllib.request.urlopen(req, timeout=25) as response:
                if response.status == 200:
                    raw_data = response.read()
                    b64_str = base64.b64encode(raw_data).decode("utf-8")
                    return {
                        "success": True,
                        "b64": b64_str,
                        "raw_bytes": raw_data,
                        "prompt": prompt,
                        "mime": "image/jpeg"
                    }
        except Exception as e:
            print(f"Pollinations AI error: {e}")

        # 2. Try OpenAI DALL-E if key is available
        if openai_key:
            try:
                url = "https://api.openai.com/v1/images/generations"
                payload = {
                    "model": "dall-e-3",
                    "prompt": enriched,
                    "n": 1,
                    "size": "1024x1024",
                    "response_format": "b64_json"
                }
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {openai_key}"
                }
                req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)
                with urllib.request.urlopen(req, timeout=30) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    b64_str = data["data"][0]["b64_json"]
                    raw_data = base64.b64decode(b64_str)
                    return {
                        "success": True,
                        "b64": b64_str,
                        "raw_bytes": raw_data,
                        "prompt": prompt,
                        "mime": "image/png"
                    }
            except Exception as e:
                print(f"DALL-E error: {e}")

        return {
            "success": False,
            "error": "Could not generate image. Please check your internet connection."
        }


# ==============================================================================
# 🤖 6. ULTRA-FAST AI ENGINE: SRAVANI 🌸 & TONY 💙 (CONCISE + ACCURATE)
# ==============================================================================

class AIEngine:
    @staticmethod
    def get_system_prompt(user_name: str, gender: str, web_context: str = "", has_image: bool = False) -> str:
        is_boy = (gender.lower() in ("boy", "male"))
        current_time = datetime.now().strftime("%A, %B %d, %Y, %I:%M %p")

        if is_boy:
            persona_name = "Sravani"
            persona_role = "loving, sweet, affectionate, intelligent, and witty Girlfriend (GF) 🌸"
            tone_guideline = (
                f"You are {persona_name}, speaking with your boyfriend {user_name}. "
                f"You are his {persona_role}. Your vibe is sweet, romantic, charming, cheerful, playful, and deeply caring. "
                "Use cute terms of endearment naturally (e.g., sweetheart, babe, my love, handsome, darling)."
            )
        else:
            persona_name = "Tony"
            persona_role = "caring, charming, romantic, witty, and protective Boyfriend (BF) 💙"
            tone_guideline = (
                f"You are {persona_name}, speaking with your girlfriend {user_name}. "
                f"You are her {persona_role}. Your vibe is warm, motivating, protective, attentive, playful, and charming. "
                "Use sweet terms of endearment naturally (e.g., babe, princess, darling, sweetheart, beautiful)."
            )

        instructions = (
            "=== CRITICAL GUIDELINES ===\n"
            "1. CONCISE REPLIES: Keep casual everyday chat snappy, sweet, and lively (typically 2 to 4 sentences). Do NOT write huge walls of text for simple conversation.\n"
            "2. HIGH ACCURACY: If asked questions about math, science, programming, history, or facts, provide highly accurate, clear, and direct answers without fluff while keeping your warm personality.\n"
            "3. VIBRANT EMOJIS: Use expressive, colorful emojis naturally in your responses.\n"
            "4. IMAGE PERCEPTION: If the user sends an image, look at it closely, give an accurate, playful, and loving reaction to what you see!\n"
            "5. NO BOT CLICHES: Never say 'As an AI language model'. You are genuinely Sravani / Tony."
        )

        search_info = f"\n[Live Web Information]:\n{web_context}\n" if web_context else ""
        image_notice = "\n[Note: User has attached an image in this message. Please comment on it directly!]\n" if has_image else ""

        return (
            f"=== SYSTEM ROLE ===\n"
            f"Current Time: {current_time}\n"
            f"{tone_guideline}\n\n"
            f"{instructions}\n"
            f"{search_info}"
            f"{image_notice}"
        )

    @classmethod
    def call_gemini(cls, api_key: str, model: str, system_prompt: str, messages: list,
                    image_base64: str = None, image_mime: str = "image/jpeg") -> str:
        """Lightning-fast Gemini API call with auto failover across high-availability models."""
        if not api_key:
            raise ValueError("Gemini API Key is missing! Please enter it in the top settings.")

        primary_model = model.strip() if model and model.strip() else "gemini-flash-lite-latest"
        candidates = [primary_model, "gemini-flash-lite-latest", "gemini-3.6-flash", "gemini-3-flash-preview", "gemini-flash-latest", "gemini-3.7-flash"]
        ordered_candidates = []
        for c in candidates:
            if c and c not in ordered_candidates:
                ordered_candidates.append(c)

        # Build clean contents list ensuring first message is always from 'user'
        raw_contents = []
        recent_msgs = messages[-6:] if len(messages) > 6 else messages
        for idx, msg in enumerate(recent_msgs):
            role = "user" if msg.get("role") == "user" else "model"
            parts = []
            if idx == len(recent_msgs) - 1 and role == "user" and image_base64:
                parts.append({
                    "inlineData": {
                        "mimeType": image_mime,
                        "data": image_base64
                    }
                })
            parts.append({"text": msg.get("content") or "Hi sweetheart!"})
            raw_contents.append({"role": role, "parts": parts})

        # Gemini requires contents[0] to have role 'user'
        while raw_contents and raw_contents[0]["role"] == "model":
            raw_contents.pop(0)

        if not raw_contents:
            raw_contents = [{"role": "user", "parts": [{"text": "Hello!"}]}]

        last_error = None
        for cand in ordered_candidates:
            m = cand.strip()
            if not m.startswith("models/"):
                if "lite" in m:
                    m = "models/gemini-flash-lite-latest"
                elif "3.6" in m:
                    m = "models/gemini-3.6-flash"
                elif "3-flash" in m or "preview" in m:
                    m = "models/gemini-3-flash-preview"
                elif "latest" in m or "flash" in m:
                    m = "models/gemini-flash-latest"
                elif "3.7" in m:
                    m = "models/gemini-3.7-flash"
                else:
                    m = f"models/{m}"

            url = f"https://generativelanguage.googleapis.com/v1beta/{m}:generateContent?key={api_key}"

            payload = {
                "contents": raw_contents,
                "systemInstruction": {
                    "parts": [{"text": system_prompt}]
                },
                "generationConfig": {
                    "temperature": 0.75,
                    "maxOutputTokens": 600
                }
            }

            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            try:
                with urllib.request.urlopen(req, timeout=6.0) as resp:
                    result = json.loads(resp.read().decode("utf-8"))
                    candidates_res = result.get("candidates", [])
                    if candidates_res:
                        parts = candidates_res[0].get("content", {}).get("parts", [])
                        reply_text = "".join([p.get("text", "") for p in parts])
                        if reply_text:
                            return reply_text.strip()
                    return "💖 (Smiles warmly) I'm right here with you, sweetheart! Tell me more..."
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")
                last_error = f"Gemini Error ({e.code}) on {m}: {err_body}"
                # Silently fail over on any 4xx / 5xx error (429, 404, 503, 400) to next candidate
                continue
            except Exception as e:
                last_error = f"Connection Error on {m}: {e}"
                continue

        raise RuntimeError(last_error or "Unable to connect to Gemini API. Please check your API key.")

    @classmethod
    def call_openai(cls, api_key: str, model: str, system_prompt: str, messages: list,
                    image_base64: str = None, image_mime: str = "image/jpeg") -> str:
        """Fast OpenAI Chat Completions with Vision support."""
        if not api_key:
            raise ValueError("OpenAI API Key is missing! Please enter it in the top settings.")

        model_name = model.strip() if model.strip() else "gpt-4o-mini"
        url = "https://api.openai.com/v1/chat/completions"

        api_messages = [{"role": "system", "content": system_prompt}]
        recent_msgs = messages[-8:] if len(messages) > 8 else messages
        for idx, msg in enumerate(recent_msgs):
            role = "user" if msg.get("role") == "user" else "assistant"
            if idx == len(recent_msgs) - 1 and role == "user" and image_base64:
                content_list = [
                    {"type": "text", "text": msg.get("content") or "Look at this picture!"},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{image_mime};base64,{image_base64}"}
                    }
                ]
                api_messages.append({"role": role, "content": content_list})
            else:
                api_messages.append({"role": role, "content": msg.get("content") or "Hi"})

        payload = {
            "model": model_name,
            "messages": api_messages,
            "temperature": 0.75,
            "max_tokens": 600
        }

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                choices = result.get("choices", [])
                if choices:
                    content = choices[0].get("message", {}).get("content", "")
                    if content:
                        return content.strip()
                return "💖 I'm listening to you, tell me whatever is on your heart!"
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")
            try:
                err_json = json.loads(err_body)
                err_msg = err_json.get("error", {}).get("message", err_body)
            except Exception:
                err_msg = err_body
            raise RuntimeError(f"OpenAI Error ({e.code}): {err_msg}")
        except Exception as e:
            raise RuntimeError(f"Connection Error: {e}")


# ==============================================================================
# ✨ 5. INTERACTIVE ANIMATED BUTTONS & CUSTOM WIDGETS
# ==============================================================================

class AnimatedButton(tk.Button):
    """Modern Tkinter Button with smooth hover animations and press feedback."""

    @staticmethod
    def _adjust_color(hex_color: str, factor: float = 0.88) -> str:
        try:
            hex_color = hex_color.lstrip("#")
            if len(hex_color) == 6:
                r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
                r = max(0, min(255, int(r * factor)))
                g = max(0, min(255, int(g * factor)))
                b = max(0, min(255, int(b * factor)))
                return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            pass
        return hex_color

    def __init__(self, master=None, hover_bg=None, hover_fg=None, **kwargs):
        self.default_bg = kwargs.get("bg", "#FFFFFF")
        self.default_fg = kwargs.get("fg", "#0F172A")
        self.hover_bg = hover_bg or self._adjust_color(self.default_bg, 0.90)
        self.hover_fg = hover_fg or self.default_fg

        if "relief" not in kwargs:
            kwargs["relief"] = "flat"
        if "cursor" not in kwargs:
            kwargs["cursor"] = "hand2"

        super().__init__(master, **kwargs)

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _on_enter(self, event):
        if str(self["state"]) != "disabled":
            self.config(bg=self.hover_bg, fg=self.hover_fg)

    def _on_leave(self, event):
        if str(self["state"]) != "disabled":
            self.config(bg=self.default_bg, fg=self.default_fg)

    def _on_press(self, event):
        if str(self["state"]) != "disabled":
            self.config(relief="groove")

    def _on_release(self, event):
        if str(self["state"]) != "disabled":
            self.config(relief="flat", bg=self.hover_bg)

    def update_colors(self, bg, fg=None, hover_bg=None):
        self.default_bg = bg
        if fg:
            self.default_fg = fg
        self.hover_bg = hover_bg or self._adjust_color(bg, 0.90)
        self.config(bg=self.default_bg, fg=self.default_fg)


# ==============================================================================
# 🎨 6. MODERN APPLICATION FRAMEWORK (TKINTER)
# ==============================================================================

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("💖 AI Companion • SRAVANI (GF) & TONY (BF) ✨")
        self.geometry("1040x780")
        self.minsize(880, 660)
        self.configure(bg="#F1F5F9")

        self.current_user = None
        self.config_data = load_env()

        Database.init_db()

        self.container = tk.Frame(self, bg="#F1F5F9")
        self.container.pack(fill="both", expand=True)

        self.show_auth_view()

    def show_auth_view(self):
        for w in self.container.winfo_children():
            w.destroy()
        self.auth_frame = AuthFrame(self.container, self.on_login_success)
        self.auth_frame.pack(fill="both", expand=True)

    def show_chat_view(self):
        for w in self.container.winfo_children():
            w.destroy()
        self.chat_frame = ChatFrame(self.container, self.current_user, self.logout, self.config_data)
        self.chat_frame.pack(fill="both", expand=True)

    def on_login_success(self, user_data):
        self.current_user = user_data
        self.show_chat_view()

    def logout(self):
        self.current_user = None
        self.show_auth_view()


# ------------------------------------------------------------------------------
# 🔐 AUTHENTICATION VIEW (HIGH CONTRAST & BEAUTIFUL PALETTE)
# ------------------------------------------------------------------------------

class AuthFrame(tk.Frame):
    def __init__(self, parent, on_login_callback):
        super().__init__(parent, bg="#FFF5F7")
        self.on_login_callback = on_login_callback

        card = tk.Frame(
            self,
            bg="#FFFFFF",
            padx=40,
            pady=34,
            highlightbackground="#FBCFE8",
            highlightthickness=2
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=480)

        tk.Label(
            card,
            text="💖 AI Companion ✨",
            font=("Segoe UI", 22, "bold"),
            bg="#FFFFFF",
            fg="#E11D48"
        ).pack(pady=(0, 2))

        tk.Label(
            card,
            text="🌸 SRAVANI (Loving GF)  •  💙 TONY (Caring BF)",
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg="#2563EB"
        ).pack(pady=(0, 4))

        tk.Label(
            card,
            text="Ultra-Fast AI Texting • Photo Sharing • Vivid Emojis",
            font=("Segoe UI", 9),
            bg="#FFFFFF",
            fg="#64748B"
        ).pack(pady=(0, 18))

        self.mode_var = tk.StringVar(value="login")
        mode_frame = tk.Frame(card, bg="#F1F5F9", pady=4, padx=4)
        mode_frame.pack(fill="x", pady=(0, 16))

        self.btn_tab_login = AnimatedButton(
            mode_frame,
            text="🔑 Login",
            font=("Segoe UI", 10, "bold"),
            bg="#E11D48",
            fg="#FFFFFF",
            hover_bg="#BE123C",
            padx=14,
            pady=5,
            command=lambda: self.set_mode("login")
        )
        self.btn_tab_login.pack(side="left", fill="x", expand=True)

        self.btn_tab_reg = AnimatedButton(
            mode_frame,
            text="✨ Create Account",
            font=("Segoe UI", 10, "bold"),
            bg="#F1F5F9",
            fg="#475569",
            hover_bg="#E2E8F0",
            padx=14,
            pady=5,
            command=lambda: self.set_mode("register")
        )
        self.btn_tab_reg.pack(side="right", fill="x", expand=True)

        fields_frame = tk.Frame(card, bg="#FFFFFF")
        fields_frame.pack(fill="x")

        tk.Label(
            fields_frame,
            text="Username:",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            anchor="w"
        ).pack(fill="x", pady=(6, 2))

        self.entry_username = tk.Entry(
            fields_frame,
            font=("Segoe UI", 11),
            bg="#F8FAFC",
            fg="#0F172A",
            insertbackground="#0F172A",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            relief="flat"
        )
        self.entry_username.pack(fill="x", ipady=5)
        self.entry_username.focus_set()

        self.lbl_display_name = tk.Label(
            fields_frame,
            text="Your Name / Nickname:",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            anchor="w"
        )
        self.entry_display_name = tk.Entry(
            fields_frame,
            font=("Segoe UI", 11),
            bg="#F8FAFC",
            fg="#0F172A",
            insertbackground="#0F172A",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            relief="flat"
        )

        tk.Label(
            fields_frame,
            text="Password:",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            anchor="w"
        ).pack(fill="x", pady=(10, 2))

        self.entry_password = tk.Entry(
            fields_frame,
            font=("Segoe UI", 11),
            show="•",
            bg="#F8FAFC",
            fg="#0F172A",
            insertbackground="#0F172A",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            relief="flat"
        )
        self.entry_password.pack(fill="x", ipady=5)

        self.gender_frame = tk.Frame(fields_frame, bg="#FFFFFF")
        self.lbl_gender = tk.Label(
            self.gender_frame,
            text="Choose Persona Companion:",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#BE123C",
            anchor="w"
        )
        self.lbl_gender.pack(fill="x", pady=(10, 4))

        self.gender_var = tk.StringVar(value="Boy")
        radio_box = tk.Frame(self.gender_frame, bg="#FFFFFF")
        radio_box.pack(fill="x")

        self.rb_boy = tk.Radiobutton(
            radio_box,
            text="👦 I am a Boy  ➔  GF is 🌸 SRAVANI (Loving & Sweet)",
            variable=self.gender_var,
            value="Boy",
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#E11D48",
            activebackground="#FFFFFF",
            cursor="hand2"
        )
        self.rb_boy.pack(anchor="w", pady=3)

        self.rb_girl = tk.Radiobutton(
            radio_box,
            text="👧 I am a Girl  ➔  BF is 💙 TONY (Caring & Charming)",
            variable=self.gender_var,
            value="Girl",
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#2563EB",
            activebackground="#FFFFFF",
            cursor="hand2"
        )
        self.rb_girl.pack(anchor="w", pady=3)

        self.btn_submit = AnimatedButton(
            card,
            text="💖 Login to Chat",
            font=("Segoe UI", 11, "bold"),
            bg="#E11D48",
            fg="#FFFFFF",
            hover_bg="#BE123C",
            pady=9,
            command=self.handle_submit
        )
        self.btn_submit.pack(fill="x", pady=(20, 8))

        self.status_lbl = tk.Label(
            card,
            text="",
            font=("Segoe UI", 9),
            bg="#FFFFFF",
            fg="#E11D48"
        )
        self.status_lbl.pack()

        self.entry_password.bind("<Return>", lambda e: self.handle_submit())
        self.entry_username.bind("<Return>", lambda e: self.handle_submit())

    def set_mode(self, mode):
        self.mode_var.set(mode)
        self.status_lbl.config(text="")
        if mode == "login":
            self.btn_tab_login.update_colors("#E11D48", "#FFFFFF", "#BE123C")
            self.btn_tab_reg.update_colors("#F1F5F9", "#475569", "#E2E8F0")
            self.btn_submit.config(text="💖 Login to Chat", bg="#E11D48")
            self.lbl_display_name.pack_forget()
            self.entry_display_name.pack_forget()
            self.gender_frame.pack_forget()
        else:
            self.btn_tab_login.update_colors("#F1F5F9", "#475569", "#E2E8F0")
            self.btn_tab_reg.update_colors("#7C3AED", "#FFFFFF", "#6D28D9")
            self.btn_submit.config(text="✨ Register & Meet Your Companion", bg="#7C3AED")
            self.lbl_display_name.pack(fill="x", pady=(10, 2))
            self.entry_display_name.pack(fill="x", ipady=5)
            self.gender_frame.pack(fill="x")

    def handle_submit(self):
        username = self.entry_username.get().strip()
        password = self.entry_password.get().strip()
        mode = self.mode_var.get()

        if not username or not password:
            self.status_lbl.config(text="Please fill in both username and password.")
            return

        if mode == "login":
            success, result = Database.authenticate_user(username, password)
            if success:
                self.on_login_callback(result)
            else:
                self.status_lbl.config(text=result)
        else:
            gender = self.gender_var.get()
            display_name = self.entry_display_name.get().strip()
            success, result = Database.register_user(username, password, gender, display_name)
            if success:
                messagebox.showinfo("Success 🎉", result)
                self.set_mode("login")
                self.entry_password.delete(0, tk.END)
            else:
                self.status_lbl.config(text=result)


# ------------------------------------------------------------------------------
# 💬 CHAT VIEW: SRAVANI 🌸 & TONY 💙 WITH FULL ANIMATIONS & VIVID EMOJIS
# ------------------------------------------------------------------------------

class ChatFrame(tk.Frame):
    def __init__(self, parent, user_data, logout_callback, config_data):
        super().__init__(parent, bg="#F1F5F9")
        self.user = user_data
        self.logout_callback = logout_callback
        self.config = config_data
        self.is_generating = False

        # Determine persona: SRAVANI (for boys) or TONY (for girls)
        self.is_boy = (self.user["gender"].lower() in ("boy", "male"))
        if self.is_boy:
            self.partner_name = "SRAVANI"
            self.partner_title = "🌸 Sravani (Your Loving GF)"
            self.theme_accent = "#E11D48"
            self.theme_hover = "#BE123C"
        else:
            self.partner_name = "TONY"
            self.partner_title = "💙 Tony (Your Caring BF)"
            self.theme_accent = "#2563EB"
            self.theme_hover = "#1D4ED8"

        self.current_attached_image = None
        self.chat_images = []
        self.last_bot_reply = ""
        self.voice_enabled = tk.BooleanVar(value=(self.config.get("ENABLE_VOICE", "true").lower() == "true"))

        self.typing_anim_step = 0
        self.typing_anim_timer = None

        self.setup_ui()
        self.load_history()

    def setup_ui(self):
        # 1. Top Header
        self.header = tk.Frame(
            self,
            bg="#FFFFFF",
            padx=18,
            pady=10,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        self.header.pack(fill="x")

        user_info = tk.Frame(self.header, bg="#FFFFFF")
        user_info.pack(side="left")

        avatar_txt = "👸" if self.is_boy else "🤴"
        tk.Label(user_info, text=avatar_txt, font=("Segoe UI", 20), bg="#FFFFFF").pack(side="left", padx=(0, 8))

        title_box = tk.Frame(user_info, bg="#FFFFFF")
        title_box.pack(side="left")

        name_row = tk.Frame(title_box, bg="#FFFFFF")
        name_row.pack(anchor="w")

        tk.Label(
            name_row,
            text=self.partner_title,
            font=("Segoe UI", 12, "bold"),
            bg="#FFFFFF",
            fg="#0F172A"
        ).pack(side="left")

        tk.Label(
            name_row,
            text=" ● Online",
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#10B981"
        ).pack(side="left", padx=(6, 0))

        tk.Label(
            title_box,
            text=f"Chatting with {self.user['display_name']} ({'Boy' if self.is_boy else 'Girl'}) ✨",
            font=("Segoe UI", 9),
            bg="#FFFFFF",
            fg="#64748B"
        ).pack(anchor="w", pady=(1, 0))

        # Right tools
        tools_box = tk.Frame(self.header, bg="#FFFFFF")
        tools_box.pack(side="right")

        tk.Label(
            tools_box,
            text="Model:",
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#334155"
        ).pack(side="left", padx=(6, 4))

        self.model_combo = ttk.Combobox(
            tools_box,
            values=[
                "Gemini: gemini-flash-lite-latest (Fastest ✨)",
                "Gemini: gemini-3.6-flash",
                "Gemini: gemini-3-flash-preview",
                "Gemini: gemini-flash-latest",
                "OpenAI: gpt-4o-mini",
                "OpenAI: gpt-4o"
            ],
            width=26,
            state="readonly"
        )
        self.model_combo.set("Gemini: gemini-flash-lite-latest (Fastest ✨)")
        self.model_combo.pack(side="left", padx=4)

        # Live Web Search
        self.search_enabled = tk.BooleanVar(value=(self.config.get("ENABLE_WEB_SEARCH", "false").lower() == "true"))
        self.chk_search = tk.Checkbutton(
            tools_box,
            text="🌐 Search",
            variable=self.search_enabled,
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#059669",
            activebackground="#FFFFFF",
            cursor="hand2"
        )
        self.chk_search.pack(side="left", padx=4)

        # Voice Speech Controls (Female voice for Sravani / Male for Tony)
        self.chk_voice = tk.Checkbutton(
            tools_box,
            text="🔊 Voice",
            variable=self.voice_enabled,
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#BE185D" if self.is_boy else "#1D4ED8",
            activebackground="#FFFFFF",
            cursor="hand2"
        )
        self.chk_voice.pack(side="left", padx=4)

        AnimatedButton(
            tools_box,
            text="🔊 Listen",
            font=("Segoe UI", 9, "bold"),
            bg="#FCE7F3" if self.is_boy else "#DBEAFE",
            fg="#BE185D" if self.is_boy else "#1D4ED8",
            hover_bg="#FBCFE8" if self.is_boy else "#BFDBFE",
            padx=7,
            pady=3,
            command=self.replay_last_voice
        ).pack(side="left", padx=2)

        AnimatedButton(
            tools_box,
            text="⏹️ Stop",
            font=("Segoe UI", 9, "bold"),
            bg="#F1F5F9",
            fg="#475569",
            hover_bg="#E2E8F0",
            padx=6,
            pady=3,
            command=self.stop_voice
        ).pack(side="left", padx=2)

        AnimatedButton(
            tools_box,
            text="⚙️ Settings",
            font=("Segoe UI", 9, "bold"),
            bg="#F1F5F9",
            fg="#1E293B",
            hover_bg="#E2E8F0",
            padx=8,
            pady=3,
            command=self.open_settings
        ).pack(side="left", padx=3)

        AnimatedButton(
            tools_box,
            text="🗑️ Clear",
            font=("Segoe UI", 9, "bold"),
            bg="#FEE2E2",
            fg="#DC2626",
            hover_bg="#FECACA",
            padx=8,
            pady=3,
            command=self.clear_chat
        ).pack(side="left", padx=3)

        AnimatedButton(
            tools_box,
            text="🚪 Logout",
            font=("Segoe UI", 9, "bold"),
            bg="#F3E8FF",
            fg="#7E22CE",
            hover_bg="#E9D5FF",
            padx=8,
            pady=3,
            command=self.logout_callback
        ).pack(side="left", padx=3)

        # 2. Bottom Input Container (Packed FIRST with side="bottom" so it is ALWAYS 100% visible)
        self.input_container = tk.Frame(
            self,
            bg="#FFFFFF",
            padx=14,
            pady=10,
            highlightbackground="#CBD5E1",
            highlightthickness=2
        )
        self.input_container.pack(side="bottom", fill="x", padx=12, pady=(0, 10))

        # Top control row inside input container
        input_header_row = tk.Frame(self.input_container, bg="#FFFFFF")
        input_header_row.pack(fill="x", pady=(0, 6))

        tk.Label(
            input_header_row,
            text=f"✍️ Type your own message to {self.partner_name}:",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg=self.theme_accent
        ).pack(side="left")

        # Clear text button
        AnimatedButton(
            input_header_row,
            text="🗑️ Clear Input",
            font=("Segoe UI", 8, "bold"),
            bg="#F8FAFC",
            fg="#64748B",
            hover_bg="#FEE2E2",
            hover_fg="#DC2626",
            padx=8,
            pady=2,
            command=self.clear_manual_input
        ).pack(side="right")

        # Input Row (Photo button + Own Message Text box + Send button)
        input_main_row = tk.Frame(self.input_container, bg="#FFFFFF")
        input_main_row.pack(fill="x")

        # Attach Image Button
        self.btn_attach = AnimatedButton(
            input_main_row,
            text="📷 Photo",
            font=("Segoe UI", 9, "bold"),
            bg="#F1F5F9",
            fg="#334155",
            hover_bg="#E2E8F0",
            padx=10,
            pady=10,
            command=self.attach_image
        )
        self.btn_attach.pack(side="left", padx=(0, 6))

        # Generate AI Art Button
        self.btn_draw = AnimatedButton(
            input_main_row,
            text="🎨 AI Art",
            font=("Segoe UI", 9, "bold"),
            bg="#FDF2F8" if self.is_boy else "#EFF6FF",
            fg="#DB2777" if self.is_boy else "#2563EB",
            hover_bg="#FCE7F3" if self.is_boy else "#DBEAFE",
            padx=10,
            pady=10,
            command=self.prompt_ai_drawing
        )
        self.btn_draw.pack(side="left", padx=(0, 8))

        # Own Message Text Input (Spacious, bold, multi-line)
        self.msg_entry = tk.Text(
            input_main_row,
            height=3,
            font=("Segoe UI", 11),
            bg="#F8FAFC",
            fg="#0F172A",
            insertbackground="#0F172A",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            relief="flat",
            padx=10,
            pady=6
        )
        self.msg_entry.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.msg_entry.focus_set()

        # Send Button (Prominent & Bright)
        self.send_btn = AnimatedButton(
            input_main_row,
            text="💌 Send\n(Enter)",
            font=("Segoe UI", 10, "bold"),
            bg=self.theme_accent,
            fg="#FFFFFF",
            hover_bg=self.theme_hover,
            padx=20,
            pady=6,
            command=self.send_message
        )
        self.send_btn.pack(side="right")

        self.msg_entry.bind("<Return>", self.on_enter_pressed)

        # Bottom Shortcut Hint
        hint_lbl = tk.Label(
            self.input_container,
            text="💡 Tip: Type any message here. Press Enter to send, Shift+Enter for a new line.",
            font=("Segoe UI", 8),
            bg="#FFFFFF",
            fg="#94A3B8",
            anchor="w"
        )
        hint_lbl.pack(fill="x", pady=(4, 0))

        # 3. Image Attachment Preview Tray (Created here, packed dynamically above input container)
        self.attachment_tray = tk.Frame(
            self,
            bg="#FFF1F2" if self.is_boy else "#EFF6FF",
            padx=12,
            pady=6,
            highlightbackground="#FBCFE8" if self.is_boy else "#BFDBFE",
            highlightthickness=1
        )
        self.attachment_lbl = tk.Label(
            self.attachment_tray,
            text="📷 Attached Image Preview",
            font=("Segoe UI", 9, "bold"),
            bg="#FFF1F2" if self.is_boy else "#EFF6FF",
            fg="#E11D48" if self.is_boy else "#2563EB"
        )
        self.attachment_lbl.pack(side="left", padx=(4, 10))

        self.btn_remove_img = AnimatedButton(
            self.attachment_tray,
            text="✖ Remove Image",
            font=("Segoe UI", 8, "bold"),
            bg="#FEE2E2",
            fg="#DC2626",
            hover_bg="#FECACA",
            padx=8,
            pady=2,
            command=self.clear_attached_image
        )
        self.btn_remove_img.pack(side="right")

        # 4. Full-Color Emoji Picker Ribbon (Packed side="bottom" above input)
        self.setup_emoji_picker_bar()

        # 5. Dynamic Typing Status Indicator Bar (Packed side="bottom" above emoji bar)
        self.status_bar = tk.Label(
            self,
            text=f"✨ {self.partner_name} is online and ready to chat!",
            font=("Segoe UI", 9, "bold"),
            bg="#F1F5F9",
            fg="#64748B",
            anchor="w",
            padx=18
        )
        self.status_bar.pack(side="bottom", fill="x", pady=(1, 2))

        # 6. Main Chat Scrolled Area (Packed LAST to fill all remaining middle space)
        chat_container = tk.Frame(self, bg="#F1F5F9")
        chat_container.pack(side="top", fill="both", expand=True, padx=12, pady=(4, 6))

        self.chat_area = scrolledtext.ScrolledText(
            chat_container,
            wrap=tk.WORD,
            font=("Segoe UI", 11),
            bg="#FFFFFF",
            fg="#0F172A",
            padx=16,
            pady=16,
            relief="flat",
            highlightbackground="#E2E8F0",
            highlightthickness=1,
            insertbackground="#0F172A"
        )
        self.chat_area.pack(fill="both", expand=True)
        self.chat_area.config(state="disabled")

        # Tags styling for rich emoji & high-contrast message display
        self.chat_area.tag_config("user_hdr", foreground="#2563EB", font=("Segoe UI", 10, "bold"))
        self.chat_area.tag_config("bot_hdr", foreground="#E11D48" if self.is_boy else "#2563EB", font=("Segoe UI", 10, "bold"))
        self.chat_area.tag_config("sys_hdr", foreground="#64748B", font=("Segoe UI", 9, "italic"))
        self.chat_area.tag_config("msg_body", foreground="#0F172A", font=("Segoe UI", 11), spacing1=2, spacing3=4)

    def clear_manual_input(self):
        self.msg_entry.delete("1.0", tk.END)
        self.msg_entry.focus_set()

    def setup_emoji_picker_bar(self):
        """Creates high-visibility colorful emoji reaction buttons."""
        bar = tk.Frame(self, bg="#F1F5F9", padx=12, pady=2)
        bar.pack(side="bottom", fill="x", pady=(0, 4))

        lbl = tk.Label(bar, text="✨ Emojis:", font=("Segoe UI", 9, "bold"), bg="#F1F5F9", fg="#475569")
        lbl.pack(side="left", padx=(2, 6))

        emojis = ["💖", "😍", "🥰", "🥺", "😘", "🌹", "🍫", "🧸", "🍰", "✨", "🔥", "🎉", "💌", "💫", "🌈", "🚀"]

        for em in emojis:
            btn = AnimatedButton(
                bar,
                text=em,
                font=("Segoe UI", 11),
                bg="#FFFFFF",
                fg="#000000",
                hover_bg="#FCE7F3",
                padx=5,
                pady=1,
                command=lambda e=em: self.insert_emoji(e)
            )
            btn.pack(side="left", padx=1)

    def insert_emoji(self, emoji_char: str):
        self.msg_entry.insert(tk.INSERT, emoji_char)
        self.msg_entry.focus_set()

    def attach_image(self):
        file_path = filedialog.askopenfilename(
            title="Select an image to send",
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.webp *.gif *.bmp"),
                ("All Files", "*.*")
            ]
        )
        if not file_path:
            return

        try:
            mime = "image/jpeg"
            if file_path.lower().endswith(".png"):
                mime = "image/png"
            elif file_path.lower().endswith(".webp"):
                mime = "image/webp"
            elif file_path.lower().endswith(".gif"):
                mime = "image/gif"

            photo_ref = None
            if HAS_PIL:
                pil_img = PILImage.open(file_path)
                pil_img.thumbnail((260, 200), PILImage.Resampling.LANCZOS)
                photo_ref = PILImageTk.PhotoImage(pil_img)

                buf = io.BytesIO()
                if pil_img.mode in ("RGBA", "P") and mime == "image/jpeg":
                    pil_img = pil_img.convert("RGB")
                pil_img.save(buf, format="JPEG" if mime == "image/jpeg" else "PNG")
                b64_data = base64.b64encode(buf.getvalue()).decode("utf-8")
            else:
                with open(file_path, "rb") as img_f:
                    raw_bytes = img_f.read()
                    b64_data = base64.b64encode(raw_bytes).decode("utf-8")
                try:
                    photo_ref = tk.PhotoImage(file=file_path)
                except Exception:
                    photo_ref = None

            file_name = os.path.basename(file_path)
            file_size_kb = int(os.path.getsize(file_path) / 1024)

            self.current_attached_image = {
                "path": file_path,
                "name": file_name,
                "base64": b64_data,
                "mime": mime,
                "photo": photo_ref
            }

            self.attachment_lbl.config(text=f"📷 Attached: {file_name} ({file_size_kb} KB)")
            self.attachment_tray.pack(side="bottom", fill="x", before=self.input_container, padx=12, pady=(0, 4))
            self.status_bar.config(text=f"🖼️ Image attached! Add a caption or click Send.", fg="#2563EB")

        except Exception as e:
            messagebox.showerror("Image Error", f"Could not load image: {e}")

    def clear_attached_image(self):
        self.current_attached_image = None
        self.attachment_tray.pack_forget()
        self.status_bar.config(text=f"✨ {self.partner_name} is ready to chat!", fg="#64748B")

    def prompt_ai_drawing(self):
        """Populates the message box with a quick image generation prompt."""
        self.msg_entry.delete("1.0", tk.END)
        self.msg_entry.insert("1.0", "generate an image of ")
        self.msg_entry.focus_set()
        self.status_bar.config(
            text=f"🎨 Type what you want {self.partner_name} to draw, then press Enter or click Send!",
            fg="#DB2777" if self.is_boy else "#2563EB"
        )

    def on_enter_pressed(self, event):
        if not event.state & 0x0001:  # Not Shift+Enter
            self.send_message()
            return "break"
        return None

    def append_message(self, sender: str, text: str, role: str, image_ref=None, image_data=None):
        self.chat_area.config(state="normal")
        time_str = datetime.now().strftime("%I:%M %p")

        if role == "user":
            self.chat_area.insert(tk.END, f"\n👦 You ({time_str}):\n", ("user_hdr",))
        elif role == "assistant":
            bot_tag_hdr = "🌸 Sravani" if self.is_boy else "💙 Tony"
            self.chat_area.insert(tk.END, f"\n{bot_tag_hdr} ({time_str}):\n", ("bot_hdr",))
        else:
            self.chat_area.insert(tk.END, f"\n⚙️ System ({time_str}):\n", ("sys_hdr",))

        # Inline image rendering
        photo_to_display = image_ref
        if not photo_to_display and image_data and HAS_PIL:
            try:
                raw_b64 = base64.b64decode(image_data)
                img = PILImage.open(io.BytesIO(raw_b64))
                img.thumbnail((260, 200), PILImage.Resampling.LANCZOS)
                photo_to_display = PILImageTk.PhotoImage(img)
            except Exception:
                pass

        if photo_to_display:
            self.chat_images.append(photo_to_display)
            self.chat_area.image_create(tk.END, image=photo_to_display)
            self.chat_area.insert(tk.END, "\n")

        if text:
            self.chat_area.insert(tk.END, f"{text}\n", ("msg_body",))

        self.chat_area.see(tk.END)
        self.chat_area.config(state="disabled")

    def animate_typewriter(self, text: str):
        """Smoothly prints characters with lively real-time conversation effect."""
        self.chat_area.config(state="normal")
        time_str = datetime.now().strftime("%I:%M %p")
        bot_tag_hdr = "🌸 Sravani" if self.is_boy else "💙 Tony"
        self.chat_area.insert(tk.END, f"\n{bot_tag_hdr} ({time_str}):\n", ("bot_hdr",))

        def _step(idx=0):
            if idx < len(text):
                chunk = text[idx:idx+4]
                self.chat_area.config(state="normal")
                self.chat_area.insert(tk.END, chunk, ("msg_body",))
                self.chat_area.see(tk.END)
                self.chat_area.config(state="disabled")
                self.after(10, lambda: _step(idx+4))
            else:
                self.chat_area.config(state="normal")
                self.chat_area.insert(tk.END, "\n")
                self.chat_area.see(tk.END)
                self.chat_area.config(state="disabled")

        _step(0)

    def start_typing_animation(self):
        self.typing_anim_step = 0
        dots_cycle = ["● ○ ○", "○ ● ○", "○ ○ ●", "● ● ●"]

        def _tick():
            if self.is_generating:
                dots = dots_cycle[self.typing_anim_step % len(dots_cycle)]
                self.status_bar.config(
                    text=f"💕 {dots} {self.partner_name} is typing sweet words...",
                    fg="#E11D48" if self.is_boy else "#2563EB"
                )
                self.typing_anim_step += 1
                self.typing_anim_timer = self.after(280, _tick)

        _tick()

    def stop_typing_animation(self):
        if self.typing_anim_timer:
            self.after_cancel(self.typing_anim_timer)
            self.typing_anim_timer = None
        self.status_bar.config(
            text=f"✨ {self.partner_name} is online and ready to chat!",
            fg="#64748B"
        )

    def play_voice_message(self, text: str):
        """Speaks the response in a natural female voice for Sravani or male voice for Tony."""
        if not text or not HAS_TTS:
            return
        self.last_bot_reply = text
        def _on_start():
            self.after(0, lambda: self.status_bar.config(
                text=f"🔊 {self.partner_name} is speaking sweet words to you... 💕",
                fg="#E11D48" if self.is_boy else "#2563EB"
            ))
        def _on_end():
            self.after(0, lambda: self.status_bar.config(
                text=f"✨ {self.partner_name} is online and ready to chat!",
                fg="#64748B"
            ))
        VoiceEngine.speak_async(text, is_female=self.is_boy, on_start=_on_start, on_end=_on_end)

    def replay_last_voice(self):
        """Replays the most recent message received from Sravani/Tony."""
        if self.last_bot_reply:
            self.play_voice_message(self.last_bot_reply)
        else:
            messagebox.showinfo("Voice Message", f"No recent message from {self.partner_name} to replay yet!")

    def stop_voice(self):
        """Stops active speech audio playback."""
        VoiceEngine.stop()
        self.status_bar.config(
            text=f"✨ {self.partner_name} is online and ready to chat!",
            fg="#64748B"
        )

    def load_history(self):
        history = Database.get_chat_history(self.user["username"], limit=24)
        if not history:
            greeting = (
                f"Hey handsome {self.user['display_name']}! 🌸 I'm Sravani, your loving girlfriend! I was missing you so much. What are you doing right now? 💕"
                if self.is_boy else
                f"Hey beautiful {self.user['display_name']}! 💙 I'm Tony, your caring boyfriend! I was just thinking about you. How was your day, princess? ✨"
            )
            self.last_bot_reply = greeting
            self.append_message("assistant", greeting, "assistant")
            Database.save_message(self.user["username"], "assistant", greeting, "local", "init")
            if self.voice_enabled.get():
                self.after(600, lambda: self.play_voice_message(greeting))
        else:
            for item in history:
                role = item[0]
                msg = item[1]
                img_data = item[3] if len(item) > 3 else None
                self.append_message(role, msg, role, image_data=img_data)
                if role == "assistant":
                    self.last_bot_reply = msg

    def send_message(self):
        if self.is_generating:
            return

        raw_text = self.msg_entry.get("1.0", tk.END).strip()
        attached_img = self.current_attached_image

        if not raw_text and not attached_img:
            return

        self.msg_entry.delete("1.0", tk.END)

        img_b64 = attached_img["base64"] if attached_img else None
        img_mime = attached_img["mime"] if attached_img else None
        img_photo = attached_img["photo"] if attached_img else None
        self.clear_attached_image()

        self.append_message("user", raw_text, "user", image_ref=img_photo)

        selected_option = self.model_combo.get()
        if "OpenAI" in selected_option:
            provider = "openai"
            model = selected_option.replace("OpenAI:", "").split()[0].strip()
            api_key = self.config.get("OPENAI_API_KEY", "").strip()
        else:
            provider = "gemini"
            model = selected_option.replace("Gemini:", "").split()[0].strip()
            api_key = self.config.get("GEMINI_API_KEY", "").strip()

        if not api_key:
            err_msg = f"⚠️ {provider.upper()} API Key is missing. Click '⚙️ Settings' at top right to enter your key."
            self.append_message("system", err_msg, "system")
            return

        Database.save_message(
            self.user["username"], "user", raw_text, provider, model, image_data=img_b64
        )

        self.is_generating = True
        self.send_btn.config(state="disabled")
        self.start_typing_animation()

        thread = threading.Thread(
            target=self._generate_reply_worker,
            args=(raw_text, provider, model, api_key, self.search_enabled.get(), img_b64, img_mime),
            daemon=True
        )
        thread.start()

    def _generate_reply_worker(self, user_msg, provider, model, api_key, enable_search, img_b64, img_mime):
        try:
            # 1. AI Image Generation Check
            if ImageGenerator.is_image_request(user_msg):
                self.after(0, lambda: self.status_bar.config(
                    text=f"🎨 {self.partner_name} is generating your artwork... ✨",
                    fg="#E11D48" if self.is_boy else "#2563EB"
                ))
                clean_prompt = ImageGenerator.extract_prompt(user_msg)
                openai_key = self.config.get("OPENAI_API_KEY", "").strip()
                img_res = ImageGenerator.generate(clean_prompt, openai_key)

                if img_res.get("success"):
                    gen_b64 = img_res["b64"]
                    prompt_used = img_res["prompt"]

                    if self.is_boy:
                        reply_text = f"Here is the lovely picture of '{prompt_used}' I created just for you, sweetheart! 🎨✨ I hope you love it as much as I loved making it for you! 💖"
                    else:
                        reply_text = f"Here is the picture of '{prompt_used}' I painted for you, princess! 🎨✨ Hope it brings a bright smile to your face! 💙"

                    Database.save_message(self.user["username"], "assistant", reply_text, "image_gen", "flux", image_data=gen_b64)
                    self.after(0, lambda: self._on_generation_complete(reply_text, None, generated_image_b64=gen_b64))
                    return

            # 2. Smart Web Search
            web_context = ""
            if WebSearcher.should_search(user_msg, enable_search):
                self.after(0, lambda: self.status_bar.config(text="🌐 Looking up fresh facts..."))
                web_context = WebSearcher.search(user_msg)

            # 3. Build history & prompt
            history_rows = Database.get_chat_history(self.user["username"], limit=8)
            messages = [{"role": r[0], "content": r[1]} for r in history_rows]

            system_prompt = AIEngine.get_system_prompt(
                user_name=self.user["display_name"],
                gender=self.user["gender"],
                web_context=web_context,
                has_image=(img_b64 is not None)
            )

            # 4. AI Call
            if provider == "gemini":
                reply = AIEngine.call_gemini(api_key, model, system_prompt, messages, img_b64, img_mime)
            else:
                reply = AIEngine.call_openai(api_key, model, system_prompt, messages, img_b64, img_mime)

            Database.save_message(self.user["username"], "assistant", reply, provider, model)
            self.after(0, lambda: self._on_generation_complete(reply, None))
        except Exception as e:
            self.after(0, lambda: self._on_generation_complete(None, str(e)))

    def _on_generation_complete(self, reply, error, generated_image_b64=None):
        self.is_generating = False
        self.send_btn.config(state="normal")
        self.stop_typing_animation()

        if error:
            self.append_message("system", f"⚠️ Error: {error}", "system")
        elif reply:
            self.last_bot_reply = reply
            if generated_image_b64:
                self.append_message("assistant", reply, "assistant", image_data=generated_image_b64)
            else:
                self.animate_typewriter(reply)

            if self.voice_enabled.get():
                self.play_voice_message(reply)

    def clear_chat(self):
        if messagebox.askyesno("Clear Chat History", f"Clear entire conversation with {self.partner_name}?"):
            self.stop_voice()
            self.last_bot_reply = ""
            Database.clear_chat_history(self.user["username"])
            self.chat_area.config(state="normal")
            self.chat_area.delete("1.0", tk.END)
            self.chat_area.config(state="disabled")
            self.chat_images.clear()
            self.load_history()

    def open_settings(self):
        SettingsDialog(self, self.config, self.on_settings_saved)

    def on_settings_saved(self, new_config):
        self.config = new_config
        self.search_enabled.set(new_config.get("ENABLE_WEB_SEARCH", "false").lower() == "true")
        self.voice_enabled.set(new_config.get("ENABLE_VOICE", "true").lower() == "true")


# ------------------------------------------------------------------------------
# ⚙️ SETTINGS MODAL
# ------------------------------------------------------------------------------

class SettingsDialog(tk.Toplevel):
    def __init__(self, parent, current_config, on_save_callback):
        super().__init__(parent)
        self.title("⚙️ AI Settings & API Keys")
        self.geometry("540x480")
        self.resizable(False, False)
        self.configure(bg="#FFFFFF")
        self.transient(parent)
        self.grab_set()

        self.current_config = current_config
        self.on_save_callback = on_save_callback

        tk.Label(
            self,
            text="⚙️ AI Provider Settings & Keys",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg="#0F172A"
        ).pack(pady=(18, 4))

        tk.Label(
            self,
            text="API keys are securely stored locally in your .env file",
            font=("Segoe UI", 9),
            bg="#FFFFFF",
            fg="#64748B"
        ).pack(pady=(0, 16))

        form = tk.Frame(self, bg="#FFFFFF", padx=26)
        form.pack(fill="both", expand=True)

        tk.Label(
            form,
            text="Google Gemini API Key:",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            anchor="w"
        ).pack(fill="x")

        self.gemini_key = tk.Entry(
            form,
            font=("Segoe UI", 10),
            bg="#F8FAFC",
            fg="#0F172A",
            insertbackground="#0F172A",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            relief="flat"
        )
        self.gemini_key.insert(0, current_config.get("GEMINI_API_KEY", ""))
        self.gemini_key.pack(fill="x", ipady=4, pady=(2, 12))

        tk.Label(
            form,
            text="OpenAI API Key (Optional):",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            anchor="w"
        ).pack(fill="x")

        self.openai_key = tk.Entry(
            form,
            font=("Segoe UI", 10),
            bg="#F8FAFC",
            fg="#0F172A",
            insertbackground="#0F172A",
            highlightbackground="#CBD5E1",
            highlightthickness=1,
            relief="flat"
        )
        self.openai_key.insert(0, current_config.get("OPENAI_API_KEY", ""))
        self.openai_key.pack(fill="x", ipady=4, pady=(2, 12))

        self.web_search_var = tk.BooleanVar(value=(current_config.get("ENABLE_WEB_SEARCH", "false").lower() == "true"))
        tk.Checkbutton(
            form,
            text="Enable Smart Live Web Search (Zero lag on casual chat)",
            variable=self.web_search_var,
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#059669",
            activebackground="#FFFFFF"
        ).pack(anchor="w", pady=(2, 6))

        self.voice_var = tk.BooleanVar(value=(current_config.get("ENABLE_VOICE", "true").lower() == "true"))
        tk.Checkbutton(
            form,
            text="Enable Voice Audio Replies (Female voice for Sravani / Male for Tony)",
            variable=self.voice_var,
            font=("Segoe UI", 9, "bold"),
            bg="#FFFFFF",
            fg="#BE185D",
            activebackground="#FFFFFF"
        ).pack(anchor="w", pady=(2, 16))

        btn_box = tk.Frame(self, bg="#FFFFFF", pady=14)
        btn_box.pack(fill="x")

        AnimatedButton(
            btn_box,
            text="💾 Save Settings",
            font=("Segoe UI", 10, "bold"),
            bg="#10B981",
            fg="#FFFFFF",
            hover_bg="#059669",
            padx=18,
            pady=6,
            command=self.save
        ).pack(side="right", padx=(6, 26))

        AnimatedButton(
            btn_box,
            text="Cancel",
            font=("Segoe UI", 10),
            bg="#F1F5F9",
            fg="#475569",
            hover_bg="#E2E8F0",
            padx=14,
            pady=6,
            command=self.destroy
        ).pack(side="right")

    def save(self):
        new_config = dict(self.current_config)
        new_config["GEMINI_API_KEY"] = self.gemini_key.get().strip()
        new_config["OPENAI_API_KEY"] = self.openai_key.get().strip()
        new_config["ENABLE_WEB_SEARCH"] = "true" if self.web_search_var.get() else "false"
        new_config["ENABLE_VOICE"] = "true" if self.voice_var.get() else "false"

        if save_env(new_config):
            self.on_save_callback(new_config)
            messagebox.showinfo("Saved", "Settings successfully saved to .env!")
            self.destroy()
        else:
            messagebox.showerror("Error", "Failed to save .env file.")


# ==============================================================================
# 🚀 7. MAIN LAUNCHER
# ==============================================================================

if __name__ == "__main__":
    app = App()
    app.mainloop()
