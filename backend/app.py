import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from database import (
    init_db, insert_solution, get_all_solutions, get_solution_by_id,
    update_solution, rate_solution, increment_recommended, log_search, get_stats,
)
from ai_engine import (
    generate_embedding, compute_similarity_tfidf, extract_keywords,
    analyze_error, rank_solutions_with_ai, generate_troubleshooting_steps,
)

app = Flask(__name__)
CORS(app)

init_db()


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "Error Resolution Assistant"})


@app.route("/api/solutions", methods=["GET"])
def list_solutions():
    solutions = get_all_solutions()
    for s in solutions:
        s["keywords"] = json.loads(s["keywords"])
        s["documentation_links"] = json.loads(s["documentation_links"])
        s.pop("embedding", None)
    return jsonify(solutions)


@app.route("/api/solutions/<int:solution_id>", methods=["GET"])
def get_solution(solution_id):
    solution = get_solution_by_id(solution_id)
    if not solution:
        return jsonify({"error": "Solution not found"}), 404
    solution["keywords"] = json.loads(solution["keywords"])
    solution["documentation_links"] = json.loads(solution["documentation_links"])
    solution.pop("embedding", None)
    return jsonify(solution)


@app.route("/api/solutions", methods=["POST"])
def create_solution():
    data = request.json
    if not data:
        return jsonify({"error": "Request body required"}), 400

    required = ["error_message", "root_cause", "solution"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required"}), 400

    if not data.get("keywords"):
        try:
            data["keywords"] = extract_keywords(data["error_message"])
        except Exception:
            data["keywords"] = []

    combined_text = f"{data['error_message']} {data['root_cause']} {data['solution']}"
    try:
        data["embedding"] = generate_embedding(combined_text)
    except Exception:
        data["embedding"] = []

    solution_id = insert_solution(data)
    return jsonify({"id": solution_id, "message": "Solution created successfully"}), 201


@app.route("/api/solutions/<int:solution_id>", methods=["PUT"])
def edit_solution(solution_id):
    existing = get_solution_by_id(solution_id)
    if not existing:
        return jsonify({"error": "Solution not found"}), 404

    data = request.json
    if not data:
        return jsonify({"error": "Request body required"}), 400

    if any(k in data for k in ["error_message", "root_cause", "solution"]):
        error_msg = data.get("error_message", existing["error_message"])
        root_cause = data.get("root_cause", existing["root_cause"])
        solution_text = data.get("solution", existing["solution"])
        combined = f"{error_msg} {root_cause} {solution_text}"
        try:
            data["embedding"] = generate_embedding(combined)
        except Exception:
            pass

    update_solution(solution_id, data)
    return jsonify({"message": "Solution updated successfully"})


@app.route("/api/solutions/<int:solution_id>/rate", methods=["POST"])
def rate(solution_id):
    existing = get_solution_by_id(solution_id)
    if not existing:
        return jsonify({"error": "Solution not found"}), 404

    data = request.json
    if data is None or "helpful" not in data:
        return jsonify({"error": "'helpful' field required (true/false)"}), 400

    rate_solution(solution_id, data["helpful"], data.get("feedback", ""))
    return jsonify({"message": "Rating submitted"})


@app.route("/api/search", methods=["POST"])
def search():
    data = request.json
    if not data or not data.get("query"):
        return jsonify({"error": "'query' is required"}), 400

    query = data["query"]
    use_ai_ranking = data.get("use_ai_ranking", True)

    all_solutions = get_all_solutions()
    if not all_solutions:
        analysis = analyze_error(query)
        troubleshooting = generate_troubleshooting_steps(query, analysis)
        log_search(query, 0)
        return jsonify({
            "results": [],
            "analysis": analysis,
            "troubleshooting": troubleshooting,
            "message": "No solutions in the knowledge base yet. Here are some troubleshooting suggestions.",
        })

    corpus_texts = [
        f"{s['error_message']} {s['root_cause']} {s['solution']}"
        for s in all_solutions
    ]
    similarities = compute_similarity_tfidf(query, corpus_texts)

    scored = []
    for i, sol in enumerate(all_solutions):
        sim = similarities[i] if i < len(similarities) else 0.0

        keywords = json.loads(sol["keywords"]) if sol["keywords"] else []
        keyword_boost = sum(
            0.05 for kw in keywords if kw.lower() in query.lower()
        )
        sim = min(sim + keyword_boost, 1.0)

        if sim > 0.1:
            sol_dict = dict(sol)
            sol_dict["similarity"] = round(sim, 4)
            sol_dict["keywords"] = keywords
            sol_dict["documentation_links"] = json.loads(sol_dict["documentation_links"]) if sol_dict["documentation_links"] else []
            sol_dict.pop("embedding", None)
            scored.append(sol_dict)

    scored.sort(key=lambda x: x["similarity"], reverse=True)
    candidates = scored[:10]

    if use_ai_ranking and candidates:
        try:
            ai_ranks = rank_solutions_with_ai(query, candidates)
            rank_map = {r["id"]: r["confidence"] for r in ai_ranks}
            for c in candidates:
                if c["id"] in rank_map:
                    c["confidence"] = rank_map[c["id"]]
                else:
                    c["confidence"] = c["similarity"] * 0.7
            candidates.sort(key=lambda x: x["confidence"], reverse=True)
        except Exception:
            for c in candidates:
                c["confidence"] = c["similarity"]
    else:
        for c in candidates:
            c["confidence"] = c["similarity"]

    for c in candidates:
        increment_recommended(c["id"])

    analysis = analyze_error(query)
    troubleshooting = None
    if not candidates or candidates[0].get("confidence", 0) < 0.6:
        try:
            troubleshooting = generate_troubleshooting_steps(query, analysis)
        except Exception:
            pass

    log_search(query, len(candidates))

    return jsonify({
        "results": candidates,
        "analysis": analysis,
        "troubleshooting": troubleshooting,
        "total_results": len(candidates),
    })


@app.route("/api/extract-keywords", methods=["POST"])
def extract_kw():
    data = request.json
    if not data or not data.get("text"):
        return jsonify({"error": "'text' is required"}), 400
    try:
        keywords = extract_keywords(data["text"])
        return jsonify({"keywords": keywords})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stats", methods=["GET"])
def stats():
    return jsonify(get_stats())


@app.route("/api/seed", methods=["POST"])
def seed_data():
    """Seed the database with sample error solutions for demonstration."""
    samples = [
        {
            "error_message": "TypeError: Cannot read properties of undefined (reading 'map')",
            "root_cause": "Attempting to call .map() on a variable that is undefined, typically because the API response hasn't loaded yet or the data structure is different than expected.",
            "solution": "Add optional chaining or a null check before calling .map(). Use `data?.items?.map()` or check `if (data && data.items)` before mapping. Also ensure your initial state matches the expected data structure.",
            "keywords": ["TypeError", "undefined", "map", "React", "JavaScript", "optional chaining"],
            "notes": "Very common in React when rendering lists from API data before the response arrives.",
            "code_snippet": "// Before (broken)\nreturn data.items.map(item => <div>{item.name}</div>);\n\n// After (fixed)\nreturn data?.items?.map(item => <div>{item.name}</div>) || <p>Loading...</p>;",
            "category": "runtime",
            "language": "JavaScript",
            "framework": "React",
        },
        {
            "error_message": "SQLSTATE[23000]: Integrity constraint violation: 1062 Duplicate entry",
            "root_cause": "Attempting to insert a record with a value that already exists in a column with a UNIQUE constraint.",
            "solution": "Use INSERT ... ON DUPLICATE KEY UPDATE for MySQL, or INSERT ... ON CONFLICT for PostgreSQL. Alternatively, check for existence before inserting, or use a transaction with proper error handling.",
            "keywords": ["SQL", "duplicate entry", "integrity constraint", "UNIQUE", "MySQL", "database"],
            "notes": "Common in batch operations or when retry logic causes duplicate inserts.",
            "code_snippet": "-- MySQL\nINSERT INTO users (email, name) VALUES ('test@example.com', 'Test')\nON DUPLICATE KEY UPDATE name = VALUES(name);\n\n-- PostgreSQL\nINSERT INTO users (email, name) VALUES ('test@example.com', 'Test')\nON CONFLICT (email) DO UPDATE SET name = EXCLUDED.name;",
            "category": "database",
            "language": "SQL",
            "framework": "",
        },
        {
            "error_message": "ModuleNotFoundError: No module named 'pandas'",
            "root_cause": "The Python package 'pandas' is not installed in the current virtual environment, or the script is using a different Python interpreter than expected.",
            "solution": "Install the package with pip: `pip install pandas`. Ensure you're using the correct virtual environment. Check with `which python` and `pip list` to verify.",
            "keywords": ["Python", "ModuleNotFoundError", "pip", "virtualenv", "pandas", "import"],
            "notes": "Always activate your virtual environment before installing packages. Use `python -m pip install` to ensure the correct pip is used.",
            "code_snippet": "# Activate venv first\nsource venv/bin/activate  # Linux/Mac\n# or\nvenv\\Scripts\\activate  # Windows\n\n# Then install\npip install pandas\n\n# Verify\npython -c \"import pandas; print(pandas.__version__)\"",
            "category": "dependency",
            "language": "Python",
            "framework": "",
        },
        {
            "error_message": "Error: EACCES: permission denied, access '/usr/local/lib/node_modules'",
            "root_cause": "npm is trying to install global packages in a directory that requires root/admin permissions.",
            "solution": "Use nvm to manage Node.js installations (recommended), or change npm's default directory. Avoid using sudo with npm.",
            "keywords": ["npm", "EACCES", "permission denied", "node_modules", "global install", "nvm"],
            "notes": "Never use 'sudo npm install -g'. It creates permission issues that cascade.",
            "code_snippet": "# Option 1: Use nvm (recommended)\ncurl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash\nnvm install node\n\n# Option 2: Change npm prefix\nmkdir ~/.npm-global\nnpm config set prefix '~/.npm-global'\n# Add to ~/.bashrc: export PATH=~/.npm-global/bin:$PATH",
            "category": "configuration",
            "language": "JavaScript",
            "framework": "Node.js",
        },
        {
            "error_message": "java.lang.OutOfMemoryError: Java heap space",
            "root_cause": "The JVM has exhausted its allocated heap memory. This can be caused by memory leaks, loading too much data at once, or insufficient JVM memory allocation.",
            "solution": "Increase heap size with -Xmx flag, profile memory usage to find leaks, use streaming for large datasets, implement pagination for database queries, and ensure proper resource cleanup.",
            "keywords": ["Java", "OutOfMemoryError", "heap space", "JVM", "memory leak", "Xmx"],
            "notes": "Use tools like VisualVM or JConsole to monitor memory usage and identify leaks.",
            "code_snippet": "# Increase JVM heap size\njava -Xmx4g -Xms2g -jar application.jar\n\n# For Spring Boot\nexport JAVA_OPTS=\"-Xmx4g -Xms2g\"\n\n# In Gradle\njvmArgs = ['-Xmx4g', '-Xms2g']",
            "category": "performance",
            "language": "Java",
            "framework": "Spring Boot",
        },
        {
            "error_message": "fatal: refusing to merge unrelated histories",
            "root_cause": "Git is preventing a merge between two branches that don't share a common ancestor commit. This often happens when a local repo and a remote repo were initialized separately.",
            "solution": "Use the --allow-unrelated-histories flag with git pull or git merge. Only use this when you're sure you want to combine two separate repository histories.",
            "keywords": ["git", "merge", "unrelated histories", "fatal", "remote", "pull"],
            "notes": "This commonly occurs when you create a new repo on GitHub with a README and then try to push an existing local repo to it.",
            "code_snippet": "# Allow unrelated histories during pull\ngit pull origin main --allow-unrelated-histories\n\n# Or during merge\ngit merge origin/main --allow-unrelated-histories\n\n# Better approach: start fresh\ngit clone <remote-url>\n# Then copy your files in",
            "category": "configuration",
            "language": "",
            "framework": "Git",
        },
        {
            "error_message": "CORS error: Access to XMLHttpRequest blocked by CORS policy: No 'Access-Control-Allow-Origin' header",
            "root_cause": "The browser is blocking cross-origin requests because the server doesn't include proper CORS headers in its response.",
            "solution": "Configure CORS on the backend server. For development, add the appropriate Access-Control-Allow-Origin headers. For production, specify allowed origins explicitly rather than using wildcard.",
            "keywords": ["CORS", "Access-Control-Allow-Origin", "cross-origin", "XMLHttpRequest", "fetch", "API"],
            "notes": "CORS is a browser security feature. The fix must be applied on the server side, not the client.",
            "code_snippet": "# Flask (Python)\nfrom flask_cors import CORS\napp = Flask(__name__)\nCORS(app, origins=['http://localhost:3000'])\n\n# Express (Node.js)\nconst cors = require('cors');\napp.use(cors({ origin: 'http://localhost:3000' }));\n\n# Spring Boot (Java)\n@CrossOrigin(origins = \"http://localhost:3000\")",
            "category": "networking",
            "language": "JavaScript",
            "framework": "Flask",
        },
        {
            "error_message": "docker: Error response from daemon: Conflict. The container name is already in use",
            "root_cause": "A Docker container with the same name already exists (either running or stopped).",
            "solution": "Remove the existing container first with 'docker rm', or use a different name, or use 'docker rm -f' to force remove a running container.",
            "keywords": ["Docker", "container", "conflict", "name", "daemon", "rm"],
            "notes": "Use 'docker ps -a' to see all containers including stopped ones.",
            "code_snippet": "# Remove the conflicting container\ndocker rm my-container\n\n# Force remove (even if running)\ndocker rm -f my-container\n\n# Or use --rm flag to auto-remove on exit\ndocker run --rm --name my-container my-image\n\n# List all containers (including stopped)\ndocker ps -a",
            "category": "configuration",
            "language": "",
            "framework": "Docker",
        },
    ]

    created = 0
    for sample in samples:
        combined = f"{sample['error_message']} {sample['root_cause']} {sample['solution']}"
        try:
            sample["embedding"] = generate_embedding(combined)
        except Exception:
            sample["embedding"] = []
        insert_solution(sample)
        created += 1

    return jsonify({"message": f"Seeded {created} sample solutions"}), 201


if __name__ == "__main__":
    app.run(debug=True, port=5000)
