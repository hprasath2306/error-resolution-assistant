import { useState } from "react";
import { Search, Loader2, Lightbulb, AlertTriangle } from "lucide-react";
import { api } from "../api";
import SolutionCard from "./SolutionCard";

export default function SearchView() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError("");
    setResults(null);

    try {
      const data = await api.search(query.trim());
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="text-center max-w-2xl mx-auto">
        <h2 className="text-3xl font-bold text-slate-900 mb-3">
          Find Solutions Instantly
        </h2>
        <p className="text-slate-600">
          Paste an error message or describe your problem in natural language.
          Our AI will find the most relevant solutions from the knowledge base.
        </p>
      </div>

      <form onSubmit={handleSearch} className="max-w-3xl mx-auto">
        <div className="relative">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Paste your error message or describe the problem..."
            className="textarea-field pr-28 min-h-32"
            rows={4}
          />
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="btn-primary absolute bottom-3 right-3 flex items-center gap-2"
          >
            {loading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Search className="w-4 h-4" />
            )}
            Search
          </button>
        </div>
      </form>

      {error && (
        <div className="max-w-3xl mx-auto bg-red-50 border border-red-200 rounded-lg p-4 flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
          <div>
            <p className="font-medium text-red-800">Search failed</p>
            <p className="text-sm text-red-600 mt-1">{error}</p>
          </div>
        </div>
      )}

      {results && (
        <div className="space-y-6">
          {results.analysis && (
            <div className="card max-w-3xl mx-auto">
              <div className="flex items-center gap-2 mb-3">
                <Lightbulb className="w-5 h-5 text-amber-500" />
                <h3 className="font-semibold text-slate-900">AI Analysis</h3>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-sm">
                {results.analysis.category && (
                  <div>
                    <span className="text-slate-500">Category:</span>
                    <span className="ml-1 font-medium capitalize">{results.analysis.category}</span>
                  </div>
                )}
                {results.analysis.language && (
                  <div>
                    <span className="text-slate-500">Language:</span>
                    <span className="ml-1 font-medium">{results.analysis.language}</span>
                  </div>
                )}
                {results.analysis.framework && (
                  <div>
                    <span className="text-slate-500">Framework:</span>
                    <span className="ml-1 font-medium">{results.analysis.framework}</span>
                  </div>
                )}
              </div>
              {results.analysis.possible_causes?.length > 0 && (
                <div className="mt-3">
                  <p className="text-sm text-slate-500 mb-1">Possible causes:</p>
                  <ul className="text-sm space-y-1">
                    {results.analysis.possible_causes.map((cause, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <span className="text-indigo-500 mt-1">•</span>
                        <span>{cause}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {results.results?.length > 0 ? (
            <div className="space-y-4">
              <h3 className="text-lg font-semibold text-slate-900">
                {results.total_results} Solution{results.total_results !== 1 ? "s" : ""} Found
              </h3>
              {results.results.map((sol) => (
                <SolutionCard key={sol.id} solution={sol} showConfidence />
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <p className="text-slate-600 mb-4">
                No matching solutions found in the knowledge base.
              </p>
            </div>
          )}

          {results.troubleshooting && (
            <div className="card max-w-3xl mx-auto bg-amber-50 border-amber-200">
              <h3 className="font-semibold text-amber-900 mb-3 flex items-center gap-2">
                <Lightbulb className="w-5 h-5" />
                AI Troubleshooting Suggestions
              </h3>
              {results.troubleshooting.steps?.length > 0 && (
                <ol className="list-decimal list-inside space-y-2 text-sm text-amber-800">
                  {results.troubleshooting.steps.map((step, i) => (
                    <li key={i}>{step}</li>
                  ))}
                </ol>
              )}
              {results.troubleshooting.tips && (
                <p className="mt-3 text-sm text-amber-700 italic">
                  💡 {results.troubleshooting.tips}
                </p>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
