import os
import json
import numpy as np
from anthropic import Anthropic
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from dotenv import load_dotenv

load_dotenv()

anthropic_client = None
_vectorizer = TfidfVectorizer(
    max_features=512,
    stop_words="english",
    ngram_range=(1, 2),
    sublinear_tf=True,
)
_corpus_fitted = False
_corpus_texts = []


def get_anthropic_client():
    global anthropic_client
    if anthropic_client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not set in environment")
        anthropic_client = Anthropic(api_key=api_key)
    return anthropic_client


def generate_embedding(text):
    """Generate a TF-IDF based vector for the given text."""
    global _corpus_fitted, _corpus_texts
    _corpus_texts.append(text)
    _corpus_fitted = False
    tfidf = TfidfVectorizer(max_features=512, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    matrix = tfidf.fit_transform([text])
    return matrix.toarray()[0].tolist()


def compute_similarity_tfidf(query_text, corpus_texts):
    """Compute cosine similarity between a query and a corpus of texts using TF-IDF."""
    if not corpus_texts:
        return []
    all_texts = corpus_texts + [query_text]
    tfidf = TfidfVectorizer(max_features=512, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    matrix = tfidf.fit_transform(all_texts)
    query_vec = matrix[-1:]
    corpus_vecs = matrix[:-1]
    similarities = cosine_similarity(query_vec, corpus_vecs)[0]
    return similarities.tolist()


def extract_keywords(error_message):
    """Use Claude to extract meaningful keywords from an error message."""
    client = get_anthropic_client()
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=300,
        messages=[
            {
                "role": "user",
                "content": f"""Extract the most important technical keywords from this error message. 
Return ONLY a JSON array of strings, no explanation.
Focus on: error types, library names, function names, status codes, file paths, and technical terms.

Error message: {error_message}""",
            }
        ],
    )
    try:
        text = response.content[0].text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        return json.loads(text)
    except (json.JSONDecodeError, IndexError):
        return []


def analyze_error(query):
    """Use Claude to analyze an error and provide structured understanding."""
    client = get_anthropic_client()
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=800,
        messages=[
            {
                "role": "user",
                "content": f"""Analyze this error/problem description and provide a structured analysis.
Return ONLY valid JSON with these fields:
- "category": one of ["runtime", "compilation", "configuration", "networking", "database", "authentication", "dependency", "performance", "general"]
- "language": detected programming language or empty string
- "framework": detected framework or empty string  
- "key_concepts": array of key technical concepts
- "possible_causes": array of 2-3 likely root causes
- "search_terms": array of terms useful for finding related solutions

Input: {query}""",
            }
        ],
    )
    try:
        text = response.content[0].text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        return json.loads(text)
    except (json.JSONDecodeError, IndexError):
        return {
            "category": "general",
            "language": "",
            "framework": "",
            "key_concepts": [],
            "possible_causes": [],
            "search_terms": [],
        }


def rank_solutions_with_ai(query, candidates):
    """Use Claude to re-rank and score candidate solutions for relevance."""
    if not candidates:
        return []

    client = get_anthropic_client()
    candidates_text = "\n\n".join(
        [
            f"[ID: {c['id']}] Error: {c['error_message'][:200]}\nRoot Cause: {c['root_cause'][:200]}\nSolution: {c['solution'][:200]}"
            for c in candidates[:10]
        ]
    )

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": f"""Given this developer's problem:
"{query}"

And these candidate solutions from our knowledge base:
{candidates_text}

Rate each candidate's relevance to the problem on a scale of 0.0 to 1.0.
Return ONLY a JSON array of objects with "id" and "confidence" fields, sorted by confidence descending.
Only include solutions with confidence > 0.3.

Example: [{{"id": 1, "confidence": 0.95}}, {{"id": 3, "confidence": 0.72}}]""",
            }
        ],
    )
    try:
        text = response.content[0].text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        return json.loads(text)
    except (json.JSONDecodeError, IndexError):
        return [{"id": c["id"], "confidence": c.get("similarity", 0.5)} for c in candidates]


def generate_troubleshooting_steps(query, analysis):
    """Generate troubleshooting steps when no exact match is found."""
    client = get_anthropic_client()
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": f"""A developer is facing this issue:
"{query}"

Analysis: {json.dumps(analysis)}

Provide practical troubleshooting steps. Return ONLY valid JSON:
{{
    "steps": ["step 1", "step 2", ...],
    "suggested_searches": ["search term 1", "search term 2"],
    "tips": "any additional tip"
}}""",
            }
        ],
    )
    try:
        text = response.content[0].text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        return json.loads(text)
    except (json.JSONDecodeError, IndexError):
        return {"steps": [], "suggested_searches": [], "tips": ""}
