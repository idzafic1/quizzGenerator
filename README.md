# 🎓 Quiz Generator

> **AI-Powered Quiz Generation using RAG (Retrieval-Augmented Generation)**

Generate custom quizzes from your textbooks, styled after your example exams!

---

## ⚠️ Important Disclaimer

> **This project was fully "vibe coded" and is intended purely for educational purposes.**
> 
> - 🎲 May contain bugs or produce incorrect answers
> - 📚 Not a reliable source of academic information
> - 🤖 AI-generated content should always be verified
> - 🎓 Use as a study aid, not as your primary learning source
> - ✅ Always double-check answers with official materials

**The creator takes no responsibility for any academic decisions made based on this tool's output.**

---

## 🚀 Features

- 📚 **Upload Textbooks** (PDF/TXT) - Your knowledge source
- 📝 **Upload Example Exams** (PDF/TXT) - Match the question style
- 🎯 **Multi-Source Selection** - Choose which sources to use
- ❓ **Interactive MCQ** - Click to answer, get instant feedback
- 🔄 **Regenerate Questions** - Don't like a question? Get a new one
- 📊 **Quiz History** - Review past quizzes
- 🔑 **Easy API Key Setup** - Built-in settings modal

---

## 💻 Installation

### Prerequisites

| Requirement | Windows | Linux/Mac |
|-------------|---------|-----------|
| Python | 3.9+ | `sudo apt install python3 python3-venv` |
| Node.js | 18+ | `sudo apt install nodejs npm` |
| Gemini API Key | [Get Free Key](https://aistudio.google.com/apikey) | Same |

### Quick Start

#### Windows
```batch
# Clone the repo
git clone https://github.com/idzafic1/quizzGenerator.git
cd quizzGenerator

# Run the start script
start.bat
```

#### Linux/Mac
```bash
# Clone the repo
git clone https://github.com/idzafic1/quizzGenerator.git
cd quizzGenerator

# Make script executable and run
chmod +x start.sh
./start.sh
```

### First-Time Setup

1. **Get your Gemini API Key** (free):
   - Go to [Google AI Studio](https://aistudio.google.com/apikey)
   - Sign in with Google
   - Click "Create API Key"
   - Copy the key

2. **Add your API key**:
   - Click the 🔑 **API Key** button in the app header
   - Paste your key and save
   - OR edit `backend/.env` manually

---

## 📖 How to Use

### Step 1: Upload Your Materials
1. **Upload a Textbook** - PDF or TXT file with your study material
2. **Upload an Example Exam** (optional) - To match its question style

### Step 2: Configure Quiz
- Select **Question Style** from uploaded exams
- Select **Answer Source** from uploaded textbooks
- Choose number of questions (1-50)
- Set difficulty and question type (optional)

### Step 3: Generate & Practice
- Click **✨ Generate Quiz**
- For MCQ: Click answers to check if correct
- Green = Correct ✓ | Red = Wrong ✗
- Use **🔄 Regenerate** to get new questions

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| AI | Google Gemini API |
| Vector Search | FAISS |
| Styling | CSS (no frameworks) |

---

## 📁 Project Structure

```
quizzGenerator/
├── backend/
│   ├── api/           # FastAPI routes
│   ├── services/      # Business logic
│   ├── storage/       # Uploaded files & indexes
│   ├── main.py        # Entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── styles/      # CSS files
│   │   └── App.jsx      # Main app
│   └── package.json
├── start.sh           # Linux/Mac launcher
├── start.bat          # Windows launcher
└── README.md
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| "API key not configured" | Add key via 🔑 button or edit `backend/.env` |
| "Rate limit reached" | Wait a few minutes or add a new API key |
| Backend won't start | Check Python 3.9+ installed, run `pip install -r requirements.txt` |
| Frontend won't start | Check Node.js installed, run `npm install` in frontend/ |
| OCR not working | Install Tesseract: `sudo apt install tesseract-ocr` |

---

## 📜 License

This project is for educational purposes only. Use at your own risk.

---

## 🙏 Acknowledgments

- Built with [Google Gemini AI](https://ai.google.dev/)
- Vector search powered by [FAISS](https://github.com/facebookresearch/faiss)
- Frontend powered by [React](https://react.dev/) + [Vite](https://vitejs.dev/)

---

**Made with ❤️ and vibes** 🎵
