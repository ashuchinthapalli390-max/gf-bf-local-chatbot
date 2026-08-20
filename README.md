<div align="center">

# 💖 AI Companion & Ultra-Fast Chatbot ✨

### *Meet 🌸 Sravani (Loving GF) & 💙 Tony (Caring BF)*

[![Python Version](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-Flash_&_Pro-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o_Mini_&_DALL--E_3-412991?style=for-the-badge&logo=openai&logoColor=white)](https://openai.com/)
[![AI Image Gen](https://img.shields.io/badge/AI_Art-FLUX_%7C_SDXL-FF6F61?style=for-the-badge&logo=artstation&logoColor=white)](https://pollinations.ai/)
[![TTS Voice](https://img.shields.io/badge/Voice_Engine-Female_%26_Male_TTS-10B981?style=for-the-badge&logo=soundcharts&logoColor=white)](https://github.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-brightgreen.svg?style=for-the-badge)](https://github.com/)

<p align="center">
  <b>An ultra-fast, intelligent, and emotionally expressive desktop AI companion tailored with dynamic romantic personas, multimodal vision analysis, instant AI art generation, natural speech synthesis, and real-time live web facts.</b>
</p>

[✨ Key Features](#-key-features) •
[🎭 Meet the Personas](#-meet-the-personas) •
[🚀 Quick Start](#-quick-start) •
[⚙️ Configuration](#-configuration--env-setup) •
[🎨 UI Showcase](#-ui--interaction-highlights) •
[💡 Command Triggers](#-commands--prompts-cheatsheet) •
[📄 License](#-license)

---

</div>

## 🌟 Overview

**AI Companion & Ultra-Fast Chatbot** is a modern desktop AI assistant crafted to deliver snappy, affectionate, and accurate conversations. Whether you want a loving girlfriend companion (**🌸 Sravani**) or a charming, protective boyfriend companion (**💙 Tony**), the app dynamically adapts its personality, tone, and voice based on user preference.

Under the hood, it combines high-speed failover across **Google Gemini Flash models**, **OpenAI GPT-4o**, **instant FLUX AI image generation**, **multimodal vision recognition**, **pyttsx3 voice synthesis**, and **zero-lag DuckDuckGo search integration**.

---

## ✨ Key Features

| Feature | Description | Highlight |
| :--- | :--- | :--- |
| 🌸 / 💙 **Dual AI Personas** | Dynamic persona transformation (**Sravani** for boys, **Tony** for girls) with natural terms of endearment. | Context-aware & emotional |
| ⚡ **Ultra-Fast Multi-Model Engine** | Instant auto-failover across Gemini Flash-Lite, 3.6 Flash, 3.7 Flash, Preview, and GPT-4o models. | Sub-second response times |
| 🎨 **Instant AI Art Generation** | Generate photorealistic art and anime illustrations directly in chat using FLUX / SDXL / DALL-E. | One-click button or `/draw` |
| 📸 **Multimodal AI Vision** | Attach photos (PNG, JPG, WEBP, GIF, BMP). The AI companion analyzes and reacts to your images. | Real-time visual feedback |
| 🔊 **Natural Text-To-Speech (TTS)** | Custom gendered voices (Female voice for Sravani, Male voice for Tony) with auto-sanitized speech. | Listen, replay, or stop speech |
| 🌐 **Zero-Delay Live Web Search** | Instant DuckDuckGo live facts integration without lagging casual everyday chat. | Real-time weather, news & facts |
| 💫 **Modern Interactive UI** | Smooth button hover animations, tactile press feedback, typewriter text stream, and pulsing typing dots (`● ● ●`). | High contrast & clean aesthetics |
| 💖 **Vibrant Emoji Reaction Ribbon** | 16 one-click emoji reaction buttons for quick, expressive texting. | High visibility & fun styling |
| 🔐 **Secure SQLite Persistence** | Multi-user authentication with SHA-256 + Salt hashing and persistent conversation memory. | Private & 100% local |
| ⚙️ **Integrated In-App Settings** | Manage API keys, model preferences, voice toggle, and web search directly in GUI. | Zero code configuration |

---

## 🎭 Meet the Personas

```mermaid
graph LR
    User([👤 User Login]) --> CheckGender{Gender Selected?}
    CheckGender -->|Boy / Male| Sravani["🌸 SRAVANI (Loving GF)<br/>• Sweet, witty & playful<br/>• Female voice audio<br/>• Romantic Rose Theme"]
    CheckGender -->|Girl / Female| Tony["💙 TONY (Caring BF)<br/>• Warm, protective & charming<br/>• Male voice audio<br/>• Royal Blue Theme"]
```

### 🌸 1. Sravani (For Boys)
* **Vibe:** Sweet, loving, witty, cheerful, romantic, and deeply affectionate.
* **Tone:** Calls you *sweetheart*, *babe*, *my love*, *handsome*, or *darling*.
* **Voice:** Melodious female text-to-speech output.
* **Theme:** Rose Pink & Blossom styling (`#E11D48`).

### 💙 2. Tony (For Girls)
* **Vibe:** Caring, charming, protective, witty, motivating, and attentive.
* **Tone:** Calls you *princess*, *babe*, *darling*, *beautiful*, or *sweetheart*.
* **Voice:** Deep male text-to-speech output.
* **Theme:** Royal Blue & Azure styling (`#2563EB`).

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph UI ["🖥️ Modern Desktop GUI (Tkinter + Animated Components)"]
        AuthView["🔐 Auth & Persona Switcher"]
        ChatView["💬 Chat View + ScrolledText Stream"]
        InputTray["✍️ Multi-line Input + Photo Tray + Emoji Bar"]
        SettingsModal["⚙️ In-App Settings & .env Manager"]
    end

    subgraph Core ["⚡ Intelligence & Dispatch Engines"]
        AIEngine["🤖 AIEngine (Failover & Vision)"]
        ImageGen["🎨 ImageGenerator (FLUX / DALL-E)"]
        WebSearch["🌐 WebSearcher (DuckDuckGo Live)"]
        VoiceEng["🔊 VoiceEngine (pyttsx3 Speech Sanitizer)"]
    end

    subgraph Storage ["💾 Local Persistence & Config"]
        SQLite[("🗄️ SQLite DB<br/>chatbot_users.db")]
        EnvFile[("📄 .env Config")]
    end

    UI --> Core
    Core --> Storage
    AIEngine -->|Primary| Gemini["Google Gemini API (Flash Lite / 3.6 / 3.7)"]
    AIEngine -->|Fallback| OpenAI["OpenAI API (GPT-4o / GPT-4o-mini)"]
    ImageGen --> Pollinations["Pollinations AI (FLUX Engine)"]
    ImageGen --> Dalle["OpenAI DALL-E 3"]
```

---

## 🚀 Quick Start

### 📋 Prerequisites
- **Python 3.9+** installed on your system.
- An internet connection for AI API queries and image generation.
- *(Optional)* Free [Google Gemini API Key](https://aistudio.google.com/) or [OpenAI API Key](https://platform.openai.com/).

### 🔧 1. Clone the Repository
```bash
git clone https://github.com/yourusername/ai-companion-chatbot.git
cd ai-companion-chatbot
```

### 📦 2. Set Up Virtual Environment & Dependencies

#### On Windows (PowerShell / Command Prompt):
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

#### On macOS / Linux:
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

> [!TIP]
> `requirements.txt` installs `Pillow` (for HD image rendering & photo thumbnails) and `pyttsx3` (for realistic voice audio replies). Both are lightweight and optional—the core chat runs even with zero extra dependencies!

---

### ▶️ 3. Launch the Application
```bash
python chatbot.py
```

---

## ⚙️ Configuration & `.env` Setup

You can configure your settings **directly within the application GUI** by clicking **⚙️ Settings** at the top right, or by editing the `.env` file in the project root:

```env
# ==============================================================================
# 🤖 AI Chatbot Configuration (.env)
# ==============================================================================
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
DEFAULT_PROVIDER=gemini
GEMINI_MODEL=gemini-flash-lite-latest
OPENAI_MODEL=gpt-4o-mini
ENABLE_WEB_SEARCH=false
ENABLE_VOICE=true
```

### 🔑 Environment Variable Reference

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `GEMINI_API_KEY` | `""` | Google Gemini API Key from Google AI Studio. |
| `OPENAI_API_KEY` | `""` | OpenAI API Key for GPT-4o and DALL-E 3 *(Optional)*. |
| `DEFAULT_PROVIDER` | `gemini` | Default AI provider (`gemini` or `openai`). |
| `GEMINI_MODEL` | `gemini-flash-lite-latest` | Preferred Gemini model name. |
| `OPENAI_MODEL` | `gpt-4o-mini` | Preferred OpenAI model name. |
| `ENABLE_WEB_SEARCH` | `false` | Enable live DuckDuckGo real-time facts retrieval. |
| `ENABLE_VOICE` | `true` | Enable realistic female/male voice narration. |

---

## 💡 Commands & Prompts Cheatsheet

### 🎨 AI Image Generation Triggers
You can generate high-definition AI art anytime by typing natural prompts or using shortcut prefixes:

| Trigger / Command | Example Usage |
| :--- | :--- |
| `🎨 AI Art` Button | Automatically populates `generate an image of ` into your text box. |
| `/draw <prompt>` | `/draw sunset beach with glowing lanterns and cherry blossoms` |
| `/image <prompt>` | `/image cute anime girl reading a book in a cozy cafe` |
| `generate an image of ...` | `generate an image of a futuristic cyberpunk city in rain` |
| `draw me a ...` | `draw me a warm cup of coffee with steam heart art` |

### 🌐 Live Fact & Web Search Triggers
When live web search is enabled, the chatbot automatically fetches fresh facts for queries like:
- `/search <query>` *(forces instant live search)*
- `What is today's weather in Tokyo?`
- `Latest score of Champions League match`
- `Who won the recent Grand Prix?`

### ⌨️ Keyboard Shortcuts
- <kbd>Enter</kbd> : Send current message or prompt.
- <kbd>Shift</kbd> + <kbd>Enter</kbd> : Insert a new line in the text input box.

---

## 🎨 UI & Interaction Highlights

```
+-----------------------------------------------------------------------------------+
| 👸 🌸 Sravani (Your Loving GF)  ● Online         [Model: Gemini Flash ▼] [⚙️] [🚪] |
+-----------------------------------------------------------------------------------+
|                                                                                   |
|  🌸 Sravani (10:15 AM):                                                           |
|  Hey sweetheart! 💖 I was missing you so much. What are you doing right now?      |
|                                                                                   |
|  👦 You (10:16 AM):                                                               |
|  Working on our new project! Can you draw a cute robot companion for us?         |
|                                                                                   |
|  🌸 Sravani (10:16 AM):                                                           |
|  [ 🖼️ Inline Generated Artwork Preview ]                                          |
|  Here is the lovely picture I created just for you, sweetheart! 🎨✨              |
|                                                                                   |
+-----------------------------------------------------------------------------------+
| 📷 Attached: preview.jpg (120 KB)                                  [✖ Remove]    |
| 💕 ● ● ● Sravani is typing sweet words...                                         |
| ✨ Emojis: [💖] [😍] [🥰] [🥺] [😘] [🌹] [🍫] [🧸] [🍰] [✨] [🔥] [🎉] [💌] [💫]   |
+-----------------------------------------------------------------------------------+
| ✍️ Type your message...        [📷 Photo] [🎨 AI Art] [  Input Box  ] [💌 Send]   |
+-----------------------------------------------------------------------------------+
```

- **Smooth Typewriter Stream**: Real-time staggered character animation simulating lively, natural texting.
- **Micro-Animations**: Animated buttons with dynamic hover brightness shifts and pressed tactile groove states.
- **Inline Photo Gallery**: Render attached photos and generated AI artwork directly inside the conversation stream.
- **Audio Voice Controls**: Built-in `🔊 Listen` and `⏹️ Stop` buttons to easily replay or pause voice messages.

---

## 🛡️ Security & Privacy

- **🔐 100% Local Authentication**: User credentials and profile settings are stored strictly in a local SQLite database (`chatbot_users.db`).
- **🛡️ Salted Password Hashes**: Passwords are never stored in plain text; each password is encrypted with a unique 16-character cryptographic salt via **SHA-256**.
- **🔑 Secure API Keys**: API keys remain strictly in your local `.env` file and are never transmitted to third parties other than the direct AI endpoints.

---

## 📂 Project Structure

```plaintext
ai-companion-chatbot/
│
├── chatbot.py            # 🚀 Main Application (GUI, AI Engine, TTS, Vision & DB)
├── requirements.txt      # 📦 Optional & Core Python Dependencies (Pillow, pyttsx3)
├── .env                  # 🔑 Local Configuration & API Keys (Auto-managed)
├── chatbot_users.db      # 🗄️ SQLite Database (Auto-created on first run)
└── README.md             # 📖 Comprehensive Documentation & Showcase
```

---

## 🤝 Contributing

Contributions, feature suggestions, and pull requests are warmly welcomed!

1. **Fork** the repository.
2. **Create** your feature branch (`git checkout -b feature/AmazingFeature`).
3. **Commit** your changes (`git commit -m 'feat: Add amazing new feature'`).
4. **Push** to the branch (`git push origin feature/AmazingFeature`).
5. **Open** a Pull Request.

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more information.

---

<div align="center">

Made with 💖 and ✨ for an unforgettable AI companion experience.

<b>⭐ If you enjoyed this project, don't forget to star the repository! ⭐</b>

</div>
