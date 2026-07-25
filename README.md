# Autonomous Medical Claim Adjudicator

A full-stack, voice-native AI agent designed to act as an elite Medical Concierge. This project seamlessly integrates **ElevenLabs Conversational AI** with a secure Python backend using the **Model Context Protocol (MCP)**, allowing the AI to dynamically interrogate a proprietary medical database during live voice interactions.

## 🚀 Key Architectural Features
- **Voice-Native Medical Concierge:** Utilizes ElevenLabs' ultra-low latency WebSocket streaming to handle full-duplex interruptions and highly empathetic healthcare interactions.
- **Model Context Protocol (MCP) Integration:** Features a robust Python-based `FastMCP` server securely exposed via SSH tunnels, allowing the AI to securely index into backend systems on demand without exposing data to the LLM's raw context window.
- **Dynamic Glassmorphism UI:** A meticulously crafted, hardware-accelerated frontend that aggressively polls the local backend structure, instantly displaying visually stunning premium verification cards the millisecond the LLM approves the identity verification.
- **Multi-layered Matching Heuristics:** Safely verifies multiple distinct identity vectors (Full Name, Date of Birth, and Member ID) asynchronously.

## 🛠️ Tech Stack
- **AI / Voice:** ElevenLabs Conversational AI, Gemini 2.5 Flash
- **Backend Infrastructure:** Python 3.12, FastMCP (Model Context Protocol).
- **Frontend Engine:** Vanilla HTML5 / Modern CSS3 (Glassmorphism aesthetics, dynamic DOM polling).
- **Networking:** Local tunneling (`localtunnel`).

## ⚡ How to Run Locally

### 1. The Mock Database (FastAPI)
```bash
cd mock-api
pip install -r requirements.txt
uvicorn app:app --port 8001
```

### 2. The MCP Server (FastMCP)
```bash
cd mcp-server
pip install -r requirements.txt
python server.py
```
*Note: Expose port `8002` securely via `npx localtunnel --port 8002` and plug the resulting URL containing the `/sse` flag into the ElevenLabs MCP dashboard.*

### 3. The User Interface
```bash
cd frontend
python -m http.server 8080
```
*Be sure to drop your custom ElevenLabs Agent ID into `frontend/index.html` on setup.*
