# 🚀 AI-Powered Code Review System

A comprehensive code review system that uses **CrewAI** for multi-agent collaboration and **LangChain** for intelligent text analysis. The system automatically analyzes submitted code files and provides structured feedback from specialized AI agents.

## ✨ Features

### 🤖 Multi-Agent AI Analysis
- **Code Reader Agent** - Understands code structure and functionality
- **Bug Finder Agent** - Detects syntax errors, logical issues, and security vulnerabilities
- **Optimization Agent** - Suggests performance and readability improvements
- **Reviewer Agent** - Synthesizes all feedback into comprehensive reports

### 🎯 Comprehensive Analysis
- **Issues Detection** - Finds bugs, security vulnerabilities, and code smells
- **Optimization Suggestions** - Performance improvements and best practices
- **Quality Metrics** - Overall quality, maintainability, performance, and security scores
- **Language Support** - Python, JavaScript, TypeScript, Java, C++, Go, Rust, and more

### 🖥️ Modern Frontend
- **File Upload** - Drag & drop or browse to upload code files
- **Code Editor** - Built-in syntax-highlighted code editor
- **Tabbed Results** - Organized display of issues, optimizations, and summary
- **Responsive Design** - Works on desktop and mobile devices

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   React + Vite  │    │   FastAPI + AI   │    │   CrewAI +      │
│   Frontend      │◄──►│   Backend        │◄──►│   LangChain     │
│                 │    │                  │    │   Agents        │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Backend Components
- **FastAPI** - High-performance API server
- **CrewAI** - Multi-agent orchestration framework
- **LangChain** - LLM integration and prompt management
- **Groq API** - Fast LLM inference for code analysis

### Frontend Components
- **React 18** - Modern UI framework
- **Vite** - Fast development and build tool
- **TailwindCSS** - Utility-first CSS framework
- **Lucide React** - Beautiful icons
- **Axios** - HTTP client for API calls

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Groq API key (get from [console.groq.com](https://console.groq.com))

### 1. Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your Groq API key:
# GROQ_API_KEY=your_groq_api_key_here

# Start the server
python -m app.main
```

The backend will run on `http://127.0.0.1:8000`

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will run on `http://localhost:5173`

## 🔧 Configuration

### Environment Variables (.env)

```bash
# API Configuration
API_HOST=127.0.0.1
API_PORT=8000

# Groq API Configuration (Required for AI analysis)
GROQ_API_KEY=your_groq_api_key_here

# Optional: Other LLM APIs
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Database (Optional)
DATABASE_URL=postgresql://user:password@localhost/codereviews
```

## 📖 Usage

### 1. Upload Code
- **File Upload**: Click "Choose File" and select a code file (.py, .js, .ts, .java, etc.)
- **Direct Input**: Paste code directly into the text area
- **Language Detection**: Automatically detects language from file extension

### 2. Run Analysis
- Click "Run AI Review" to start the multi-agent analysis
- The system will process your code through 4 specialized agents
- Results appear in organized tabs: Issues, Optimizations, Summary

### 3. Review Results

#### Issues Tab
- **Critical/High**: Security vulnerabilities, syntax errors
- **Medium**: Logic issues, code smells
- **Low**: Style issues, minor improvements
- Each issue includes line numbers, descriptions, and fix suggestions

#### Optimizations Tab
- Performance improvements
- Code readability enhancements
- Best practice recommendations
- Before/after code examples

#### Summary Tab
- Overall quality assessment
- Maintainability score
- Performance evaluation
- Security assessment
- Key recommendations

## 🔌 API Endpoints

### Health Check
```http
GET /api/health
```

### Code Review
```http
POST /api/review
Content-Type: application/json

{
  "code": "def hello():\n    print('Hello, World!')",
  "language": "python"
}
```

### File Upload
```http
POST /api/upload
Content-Type: multipart/form-data

file: <code_file>
language: python (optional)
```

### Supported Languages
```http
GET /api/supported-languages
```

## 🧠 AI Agents

### Code Reader Agent
- **Role**: Code structure analysis specialist
- **Goal**: Understand code functionality and organization
- **Output**: Detailed structural analysis

### Bug Finder Agent
- **Role**: Bug detection expert
- **Goal**: Identify potential issues and vulnerabilities
- **Output**: Categorized list of issues with severity levels

### Optimization Agent
- **Role**: Performance and quality specialist
- **Goal**: Suggest improvements for better code
- **Output**: Optimization recommendations with examples

### Reviewer Agent
- **Role**: Senior code reviewer
- **Goal**: Synthesize all feedback into actionable reports
- **Output**: Comprehensive review summary

## 🛠️ Development

### Project Structure
```
code-review-system/
├── backend/
│   ├── app/
│   │   ├── crew/
│   │   │   ├── agents.py          # AI agent definitions
│   │   │   ├── tasks.py           # Agent task definitions
│   │   │   └── review_crew.py     # Main orchestration
│   │   ├── config.py              # Configuration
│   │   ├── schemas.py             # Pydantic models
│   │   ├── main.py                # FastAPI application
│   │   └── langchain_utils.py     # LangChain utilities
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── App.jsx                # Main React component
│   │   ├── main.jsx               # Entry point
│   │   └── index.css              # Styles
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
└── README.md
```

### Adding New Languages
1. Update `supportedLanguages` in `App.jsx`
2. Add language detection in `handleFileUpload`
3. Add language-specific analysis in `review_crew.py`

### Extending Analysis
1. Add new agent types in `agents.py`
2. Create corresponding tasks in `tasks.py`
3. Update the crew workflow in `review_crew.py`

## 🔍 Troubleshooting

### Backend Issues
- **Import Errors**: Install dependencies with `pip install -r requirements.txt`
- **API Key Issues**: Ensure Groq API key is set in `.env` file
- **Port Conflicts**: Change `API_PORT` in `.env` if 8000 is occupied

### Frontend Issues
- **Build Errors**: Run `npm install` to install dependencies
- **API Connection**: Ensure backend is running on correct port
- **Styling Issues**: Verify TailwindCSS is properly configured

### Common Solutions
- **Blank Page**: Check browser console for errors
- **No Analysis**: Verify API key configuration
- **Slow Performance**: Consider using smaller code files for analysis

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🙏 Acknowledgments

- **CrewAI** - Multi-agent AI framework
- **LangChain** - LLM application framework
- **Groq** - Fast LLM inference
- **FastAPI** - Modern Python web framework
- **React** - UI library
- **TailwindCSS** - CSS framework

---

**Built with ❤️ using AI-powered multi-agent collaboration**