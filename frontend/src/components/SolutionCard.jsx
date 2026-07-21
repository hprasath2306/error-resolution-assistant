import { useState } from "react";
import { ThumbsUp, ThumbsDown, ChevronDown, ChevronUp, ExternalLink, Tag, Code } from "lucide-react";
import { api } from "../api";

export default function SolutionCard({ solution, showConfidence = false }) {
  const [expanded, setExpanded] = useState(false);
  const [rated, setRated] = useState(null);
  const [ratingFeedback, setRatingFeedback] = useState("");

  const confidence = solution.confidence || solution.similarity || 0;
  const confidencePercent = Math.round(confidence * 100);

  const getConfidenceColor = (pct) => {
    if (pct >= 80) return "text-emerald-700 bg-emerald-50 border-emerald-200";
    if (pct >= 60) return "text-blue-700 bg-blue-50 border-blue-200";
    if (pct >= 40) return "text-amber-700 bg-amber-50 border-amber-200";
    return "text-slate-700 bg-slate-50 border-slate-200";
  };

  const handleRate = async (helpful) => {
    try {
      await api.rateSolution(solution.id, helpful, ratingFeedback);
      setRated(helpful);
    } catch {
      // silently fail
    }
  };

  return (
    <div className="card hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-2">
            {showConfidence && (
              <span className={`text-xs font-semibold px-2 py-0.5 rounded-full border ${getConfidenceColor(confidencePercent)}`}>
                {confidencePercent}% match
              </span>
            )}
            {solution.category && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 capitalize">
                {solution.category}
              </span>
            )}
            {solution.language && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-violet-50 text-violet-700">
                {solution.language}
              </span>
            )}
            {solution.framework && (
              <span className="text-xs px-2 py-0.5 rounded-full bg-cyan-50 text-cyan-700">
                {solution.framework}
              </span>
            )}
          </div>
          <h4 className="font-mono text-sm text-red-600 bg-red-50 px-3 py-2 rounded-lg mb-3 break-all">
            {solution.error_message}
          </h4>
          <div className="mb-3">
            <p className="text-sm font-medium text-slate-700 mb-1">Root Cause</p>
            <p className="text-sm text-slate-600">{solution.root_cause}</p>
          </div>
          <div>
            <p className="text-sm font-medium text-slate-700 mb-1">Solution</p>
            <p className="text-sm text-slate-600 whitespace-pre-wrap">{solution.solution}</p>
          </div>
        </div>
      </div>

      {(solution.code_snippet || solution.notes || solution.keywords?.length > 0) && (
        <button
          onClick={() => setExpanded(!expanded)}
          className="flex items-center gap-1 text-sm text-indigo-600 hover:text-indigo-700 mt-4 font-medium"
        >
          {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          {expanded ? "Show less" : "Show more details"}
        </button>
      )}

      {expanded && (
        <div className="mt-4 pt-4 border-t border-slate-100 space-y-4">
          {solution.code_snippet && (
            <div>
              <p className="text-sm font-medium text-slate-700 mb-2 flex items-center gap-1">
                <Code className="w-4 h-4" /> Code Snippet
              </p>
              <pre className="bg-slate-900 text-slate-100 p-4 rounded-lg text-xs overflow-x-auto">
                <code>{solution.code_snippet}</code>
              </pre>
            </div>
          )}
          {solution.notes && (
            <div>
              <p className="text-sm font-medium text-slate-700 mb-1">Notes</p>
              <p className="text-sm text-slate-600 italic">{solution.notes}</p>
            </div>
          )}
          {solution.keywords?.length > 0 && (
            <div>
              <p className="text-sm font-medium text-slate-700 mb-2 flex items-center gap-1">
                <Tag className="w-4 h-4" /> Keywords
              </p>
              <div className="flex flex-wrap gap-1.5">
                {solution.keywords.map((kw, i) => (
                  <span key={i} className="text-xs px-2 py-1 bg-slate-100 text-slate-600 rounded-md">
                    {kw}
                  </span>
                ))}
              </div>
            </div>
          )}
          {solution.documentation_links?.length > 0 && (
            <div>
              <p className="text-sm font-medium text-slate-700 mb-2">Documentation</p>
              <div className="space-y-1">
                {solution.documentation_links.map((link, i) => (
                  <a
                    key={i}
                    href={link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-1 text-sm text-indigo-600 hover:underline"
                  >
                    <ExternalLink className="w-3 h-3" /> {link}
                  </a>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      <div className="flex items-center justify-between mt-4 pt-4 border-t border-slate-100">
        <div className="flex items-center gap-4 text-xs text-slate-500">
          <span>👍 {solution.upvotes || 0}</span>
          <span>👎 {solution.downvotes || 0}</span>
          <span>Recommended {solution.times_recommended || 0}×</span>
        </div>
        {rated === null ? (
          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-500">Helpful?</span>
            <button
              onClick={() => handleRate(true)}
              className="p-1.5 rounded-lg hover:bg-emerald-50 text-slate-400 hover:text-emerald-600 transition-colors"
            >
              <ThumbsUp className="w-4 h-4" />
            </button>
            <button
              onClick={() => handleRate(false)}
              className="p-1.5 rounded-lg hover:bg-red-50 text-slate-400 hover:text-red-600 transition-colors"
            >
              <ThumbsDown className="w-4 h-4" />
            </button>
          </div>
        ) : (
          <span className="text-xs text-emerald-600 font-medium">
            Thanks for your feedback!
          </span>
        )}
      </div>
    </div>
  );
}
