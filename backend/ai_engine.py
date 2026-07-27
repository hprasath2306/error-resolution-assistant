import os
import json
import httpx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from dotenv import load_dotenv
from google import genai

load_dotenv()

_gemini_client = None


def get_gemini_client():
    global _gemini_client
    if _gemini_client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not set in environment")
        http_client = httpx.Client(verify=False)
        _gemini_client = genai.Client(
            api_key=api_key,
            http_options={"httpxClient": http_client},
        )
    return _gemini_client


def call_gemini(prompt):
    """Send a prompt to Gemini and return the text response."""
    client = get_gemini_client()
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt,
    )
    return response.text.strip()


def generate_embedding(text):
    """Generate a TF-IDF based vector for the given text."""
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


def parse_json_response(text):
    """Extract JSON from a Gemini response that may include markdown fences."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(text)


def extract_keywords(error_message):
    """Use Gemini to extract meaningful keywords from an error message."""
    prompt = f"""Extract the most important technical keywords from this error message. 
Return ONLY a JSON array of strings, no explanation.
Focus on: error types, library names, function names, status codes, file paths, and technical terms.

Error message: {error_message}"""

    try:
        text = call_gemini(prompt)
        return parse_json_response(text)
    except (json.JSONDecodeError, Exception):
        return []


def analyze_error(query):
    """Use Gemini to analyze an error and provide structured understanding."""
    prompt = f"""Analyze this error/problem description and provide a structured analysis.
Return ONLY valid JSON with these fields:
- "category": one of ["runtime", "compilation", "configuration", "networking", "database", "authentication", "dependency", "performance", "general"]
- "language": detected programming language or empty string
- "framework": detected framework or empty string  
- "key_concepts": array of key technical concepts
- "possible_causes": array of 2-3 likely root causes
- "search_terms": array of terms useful for finding related solutions

Input: {query}"""

    try:
        text = call_gemini(prompt)
        return parse_json_response(text)
    except (json.JSONDecodeError, Exception):
        return {
            "category": "general",
            "language": "",
            "framework": "",
            "key_concepts": [],
            "possible_causes": [],
            "search_terms": [],
        }


def rank_solutions_with_ai(query, candidates):
    """Use Gemini to re-rank and score candidate solutions for relevance."""
    if not candidates:
        return []

    candidates_text = "\n\n".join(
        [
            f"[ID: {c['id']}] Error: {c['error_message'][:200]}\nRoot Cause: {c['root_cause'][:200]}\nSolution: {c['solution'][:200]}"
            for c in candidates[:10]
        ]
    )

    prompt = f"""Given this developer's problem:
"{query}"

And these candidate solutions from our knowledge base:
{candidates_text}

Rate each candidate's relevance to the problem on a scale of 0.0 to 1.0.
Return ONLY a JSON array of objects with "id" and "confidence" fields, sorted by confidence descending.
Only include solutions with confidence > 0.3.

Example: [{{"id": 1, "confidence": 0.95}}, {{"id": 3, "confidence": 0.72}}]"""

    try:
        text = call_gemini(prompt)
        return parse_json_response(text)
    except (json.JSONDecodeError, Exception):
        return [{"id": c["id"], "confidence": c.get("similarity", 0.5)} for c in candidates]


def generate_troubleshooting_steps(query, analysis):
    """Generate troubleshooting steps when no exact match is found."""
    prompt = f"""A developer is facing this issue:
"{query}"

Analysis: {json.dumps(analysis)}

Provide practical troubleshooting steps. Return ONLY valid JSON:
{{
    "steps": ["step 1", "step 2", ...],
    "suggested_searches": ["search term 1", "search term 2"],
    "tips": "any additional tip"
}}"""

    try:
        text = call_gemini(prompt)
        return parse_json_response(text)
    except (json.JSONDecodeError, Exception):
        return {"steps": [], "suggested_searches": [], "tips": ""}
