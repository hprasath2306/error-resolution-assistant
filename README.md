# ErrorResolve AI - Enterprise Error Resolution Assistant

An AI-powered knowledge assistant that stores and learns from previously resolved technical issues. When a developer encounters an error, the system uses semantic search and Google Gemini AI to find the most relevant verified solutions instantly.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────┐
│  React Frontend │────▶│  Flask Backend   │────▶│  Gemini AI   │
│  (Vite + TW)   │◀────│  (REST API)      │◀────│  (Google)    │
└─────────────────┘     └────────┬─────────┘     └──────────────┘
                                 │
                        ┌────────┴─────────┐
                        │  SQLite + TF-IDF  │
                        │  Search Engine    │
                        └──────────────────┘
```

## Features

- **AI-Powered Semantic Search**: Uses TF-IDF vectorization for similarity search, plus Gemini AI for intelligent re-ranking
- **Automatic Keyword Extraction**: Gemini AI extracts technical keywords from error messages
- **Natural Language Understanding**: Describe problems in plain English and get relevant matches
- **Confidence Scoring**: AI ranks results with confidence percentages
- **Troubleshooting Generation**: When no exact match exists, Gemini generates troubleshooting steps
- **Rating System**: Upvote/downvote solutions to improve quality over time
- **Knowledge Base Browser**: Filter and browse all stored solutions
- **Analytics Dashboard**: Track usage metrics and popular categories

## Tech Stack

| Layer     | Technology                              |
|-----------|----------------------------------------|
| Frontend  | React 19, Vite, Tailwind CSS 4, Lucide |
| Backend   | Python Flask, Flask-CORS                |
| AI/ML     | Google Gemini 2.0 Flash, scikit-learn (TF-IDF + Cosine Similarity) |
| Database  | SQLite (zero config)                    |
| Search    | TF-IDF vectorization + AI re-ranking    |

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Google Gemini API key (free tier available at https://aistudio.google.com/apikey)

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Run the server
python app.py
```

The backend runs at `http://localhost:5000`.

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend runs at `http://localhost:5173` and proxies API requests to the backend.

### 3. Load Sample Data

Click **"Load Sample Data"** in the Browse tab, or call:

```bash
curl -X POST http://localhost:5000/api/seed
```

## API Endpoints

| Method | Endpoint                      | Description                          |
|--------|-------------------------------|--------------------------------------|
| GET    | `/api/health`                 | Health check                         |
| POST   | `/api/search`                 | AI-powered semantic search           |
| GET    | `/api/solutions`              | List all solutions                   |
| POST   | `/api/solutions`              | Create a new solution                |
| GET    | `/api/solutions/:id`          | Get solution by ID                   |
| PUT    | `/api/solutions/:id`          | Update a solution                    |
| POST   | `/api/solutions/:id/rate`     | Rate a solution (helpful/not)        |
| POST   | `/api/extract-keywords`       | AI keyword extraction                |
| GET    | `/api/stats`                  | Dashboard statistics                 |
| POST   | `/api/seed`                   | Load sample data                     |

## How It Works

1. **Adding Solutions**: When a developer resolves an error, they add it to the knowledge base with the error message, root cause, solution, code snippets, and keywords.

2. **TF-IDF Vectorization**: The system builds TF-IDF vectors from all solution texts for efficient similarity matching.

3. **Semantic Search**: When a query comes in, it's vectorized alongside the corpus and compared using cosine similarity.

4. **AI Re-ranking**: The top candidates are sent to Gemini AI, which re-ranks them based on contextual understanding and assigns confidence scores.

5. **Analysis & Troubleshooting**: Gemini analyzes the error to identify category, language, framework, and possible causes. If no good match exists, it generates troubleshooting steps.

6. **Continuous Learning**: The rating system and usage tracking help surface the best solutions over time.

## Project Structure

```
error-resolution-assistant/
├── backend/
│   ├── app.py              # Flask application & routes
│   ├── database.py         # SQLite database operations
│   ├── ai_engine.py        # Gemini AI & search logic
│   ├── requirements.txt    # Python dependencies
│   └── .env.example        # Environment template
├── frontend/
│   ├── src/
│   │   ├── App.jsx         # Main application shell
│   │   ├── api.js          # API client
│   │   ├── components/
│   │   │   ├── SearchView.jsx      # Search interface
│   │   │   ├── SolutionCard.jsx    # Solution display card
│   │   │   ├── AddSolutionView.jsx # Add solution form
│   │   │   ├── BrowseView.jsx      # Browse knowledge base
│   │   │   └── StatsView.jsx       # Analytics dashboard
│   │   ├── index.css       # Tailwind styles
│   │   └── main.jsx        # Entry point
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── run.sh                  # Start script (Mac/Linux/Git Bash)
├── run.bat                 # Start script (Windows CMD)
└── README.md
```
