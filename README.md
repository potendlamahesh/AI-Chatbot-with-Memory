# 🧠 NeuralChat — AI Chatbot with Memory & Document Q&A

A powerful AI chatbot built with **Streamlit + Groq API** (Llama 3.3 70B).  
Features full conversation memory, multi-document Q&A, and a sleek dark UI.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔗 **Full Memory** | Every message is stored and sent as context each turn |
| 📄 **Document Q&A** | Upload PDF, DOCX, or TXT — ask questions from them |
| ⚡ **Groq Fast Inference** | Llama-3.3-70B, Mixtral, Gemma via Groq's blazing API |
| 🎛 **Model Controls** | Switch models, adjust temperature & max tokens live |
| 💾 **Export History** | Download full conversation as JSON |
| 🎨 **Beautiful UI** | Custom dark theme with animations |

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your Groq API key
Either export it:
```bash
export GROQ_API_KEY="............................."
```
Or it's already embedded in `app.py` for convenience.

### 3. Run the app
```bash
streamlit run app.py
```
The app opens at **http://localhost:8501**

---

## 📁 Project Structure
```
chatbot/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🧠 How Memory Works

Every time you send a message, the **entire conversation history** is included in the API request:

```
System Prompt (personality + any uploaded document text)
    ↓
User: "Hello!"
Assistant: "Hi! How can I help?"
User: "Remember I like Python"
Assistant: "Got it!"
User: "What do I like?"        ← the model sees ALL previous messages
Assistant: "You like Python!"  ← perfect memory!
```

The `st.session_state.messages` list acts as the in-memory store for the session.

---

## 📄 Document Q&A Flow

1. Upload a **PDF / DOCX / TXT** file via the sidebar
2. The text is extracted and injected into the **system prompt**
3. Ask any question — the model answers using the document content

---

## 🎛 Models Available

| Model | Best For |
|---|---|
| `llama-3.3-70b-versatile` | Best quality, all tasks |
| `llama-3.1-8b-instant` | Fastest responses |
| `mixtral-8x7b-32768` | Long context (32K tokens) |
| `gemma2-9b-it` | Efficient, factual Q&A |

---

## 🔑 Get Your Own Groq API Key
Visit: https://console.groq.com/keys (free tier available)

---

## 💡 Tips

- Use **temperature 0.1–0.3** for factual/document Q&A
- Use **temperature 0.7–1.0** for creative tasks
- Click **"New Conversation"** to clear memory and start fresh
- Use **quick prompt buttons** at the bottom for common document tasks

## Screenshots

| Chat | Features |
|---|---|
| <img src="https://raw.githubusercontent.com/potendlamahesh/freelacer-/main/assets/images/chatbot-chat.jpg" width="260"> | <img src="https://raw.githubusercontent.com/potendlamahesh/freelacer-/main/assets/images/chatbot-features.jpg" width="260"> |
