# 🚀 Research Agent API (FastAPI + AI Tools)

A production-ready AI-powered research agent built with FastAPI.
This project integrates web search and LLM capabilities to deliver real-time research responses via API.

---

## 🔥 Features

* FastAPI-based REST API
* Real-time web search using Tavily
* AI-powered responses using Groq
* Clean modular architecture
* Logging system
* Environment-based configuration

---

## 🛠 Tech Stack

* Python 3.10+
* FastAPI
* Uvicorn
* Pydantic
* Tavily API
* Groq API

---

## 📁 Project Structure

```
Agent/
│
├── api/
│   └── web.py          # FastAPI app
│
├── web_search/
│   └── test_tavily.py # Core AI agent logic
│
├── .env
├── requirements.txt
├── README.md
```

---

## ⚙️ Setup Instructions

### 1. Clone the repo

```
git clone https://github.com/your-username/research-agent.git
cd research-agent
```

### 2. Create virtual environment

```
python -m venv .venv
```

### 3. Activate environment

**Windows**

```
.venv\Scripts\activate
```

**Mac/Linux**

```
source .venv/bin/activate
```

### 4. Install dependencies

```
pip install -r requirements.txt
```

### 5. Setup environment variables

Create `.env` file:

```
GROQ_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
```

---

## 🚀 Run the API

```
uvicorn api.web:app --reload
```

---

## 📡 API Endpoints

| Method | Endpoint    | Description      |
| ------ | ----------- | ---------------- |
| GET    | `/`         | Health check     |
| POST   | `/research` | Perform research |
| GET    | `/health`   | API status       |

---

## 📘 API Docs

After running:

```
http://127.0.0.1:8000/docs
```

---

## 🧠 Future Improvements

* Add memory-based context
* Improve response formatting with LLM
* Add frontend dashboard
* Deploy to cloud (Render / AWS)

---

## ⚠️ Notes

* Never commit `.env` file
* Use virtual environment for isolation

---

## 👨‍💻 Author

Akash Baral
