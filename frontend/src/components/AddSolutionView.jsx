import { useState } from "react";
import { Save, Loader2, Wand2, X } from "lucide-react";
import { api } from "../api";

const CATEGORIES = [
  "runtime", "compilation", "configuration", "networking",
  "database", "authentication", "dependency", "performance", "general",
];

export default function AddSolutionView({ onSuccess }) {
  const [form, setForm] = useState({
    error_message: "",
    root_cause: "",
    solution: "",
    keywords: [],
    notes: "",
    code_snippet: "",
    documentation_links: [],
    category: "general",
    language: "",
    framework: "",
  });
  const [keywordInput, setKeywordInput] = useState("");
  const [linkInput, setLinkInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [extracting, setExtracting] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState("");

  const updateField = (field, value) => setForm((f) => ({ ...f, [field]: value }));

  const addKeyword = () => {
    const kw = keywordInput.trim();
    if (kw && !form.keywords.includes(kw)) {
      updateField("keywords", [...form.keywords, kw]);
    }
    setKeywordInput("");
  };

  const removeKeyword = (kw) => {
    updateField("keywords", form.keywords.filter((k) => k !== kw));
  };

  const addLink = () => {
    const link = linkInput.trim();
    if (link && !form.documentation_links.includes(link)) {
      updateField("documentation_links", [...form.documentation_links, link]);
    }
    setLinkInput("");
  };

  const removeLink = (link) => {
    updateField("documentation_links", form.documentation_links.filter((l) => l !== link));
  };

  const handleExtractKeywords = async () => {
    if (!form.error_message.trim()) return;
    setExtracting(true);
    try {
      const { keywords } = await api.extractKeywords(form.error_message);
      updateField("keywords", [...new Set([...form.keywords, ...keywords])]);
    } catch {
      // silently fail
    } finally {
      setExtracting(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setSuccess(false);

    try {
      await api.createSolution(form);
      setSuccess(true);
      setForm({
        error_message: "", root_cause: "", solution: "", keywords: [],
        notes: "", code_snippet: "", documentation_links: [],
        category: "general", language: "", framework: "",
      });
      setTimeout(() => onSuccess?.(), 1500);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto">
      <h2 className="text-2xl font-bold text-slate-900 mb-2">Add a Solution</h2>
      <p className="text-slate-600 mb-6">
        Share your knowledge by documenting an error and its solution.
      </p>

      {success && (
        <div className="bg-emerald-50 border border-emerald-200 rounded-lg p-4 mb-6">
          <p className="text-emerald-800 font-medium">Solution saved successfully!</p>
        </div>
      )}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
          <p className="text-red-800">{error}</p>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1.5">
            Error Message *
          </label>
          <textarea
            value={form.error_message}
            onChange={(e) => updateField("error_message", e.target.value)}
            placeholder="Paste the exact error message here..."
            className="textarea-field font-mono text-sm"
            rows={3}
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1.5">
            Root Cause *
          </label>
          <textarea
            value={form.root_cause}
            onChange={(e) => updateField("root_cause", e.target.value)}
            placeholder="Explain why this error occurs..."
            className="textarea-field"
            rows={3}
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1.5">
            Solution *
          </label>
          <textarea
            value={form.solution}
            onChange={(e) => updateField("solution", e.target.value)}
            placeholder="Describe how to fix this error..."
            className="textarea-field"
            rows={4}
            required
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1.5">
            Code Snippet
          </label>
          <textarea
            value={form.code_snippet}
            onChange={(e) => updateField("code_snippet", e.target.value)}
            placeholder="Add example code showing the fix..."
            className="textarea-field font-mono text-sm"
            rows={4}
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">Category</label>
            <select
              value={form.category}
              onChange={(e) => updateField("category", e.target.value)}
              className="input-field"
            >
              {CATEGORIES.map((cat) => (
                <option key={cat} value={cat}>{cat.charAt(0).toUpperCase() + cat.slice(1)}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">Language</label>
            <input
              value={form.language}
              onChange={(e) => updateField("language", e.target.value)}
              placeholder="e.g., Python, Java"
              className="input-field"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">Framework</label>
            <input
              value={form.framework}
              onChange={(e) => updateField("framework", e.target.value)}
              placeholder="e.g., React, Spring"
              className="input-field"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1.5">Keywords</label>
          <div className="flex gap-2 mb-2">
            <input
              value={keywordInput}
              onChange={(e) => setKeywordInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), addKeyword())}
              placeholder="Add a keyword..."
              className="input-field"
            />
            <button type="button" onClick={addKeyword} className="btn-secondary whitespace-nowrap">
              Add
            </button>
            <button
              type="button"
              onClick={handleExtractKeywords}
              disabled={extracting || !form.error_message}
              className="btn-secondary whitespace-nowrap flex items-center gap-1"
            >
              {extracting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Wand2 className="w-4 h-4" />}
              AI Extract
            </button>
          </div>
          {form.keywords.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {form.keywords.map((kw) => (
                <span key={kw} className="inline-flex items-center gap-1 text-xs px-2 py-1 bg-indigo-50 text-indigo-700 rounded-md">
                  {kw}
                  <button type="button" onClick={() => removeKeyword(kw)} className="hover:text-red-500">
                    <X className="w-3 h-3" />
                  </button>
                </span>
              ))}
            </div>
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1.5">Documentation Links</label>
          <div className="flex gap-2 mb-2">
            <input
              value={linkInput}
              onChange={(e) => setLinkInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), addLink())}
              placeholder="https://..."
              className="input-field"
            />
            <button type="button" onClick={addLink} className="btn-secondary whitespace-nowrap">
              Add
            </button>
          </div>
          {form.documentation_links.length > 0 && (
            <div className="space-y-1">
              {form.documentation_links.map((link) => (
                <div key={link} className="flex items-center gap-2 text-sm">
                  <a href={link} target="_blank" rel="noopener noreferrer" className="text-indigo-600 hover:underline truncate">
                    {link}
                  </a>
                  <button type="button" onClick={() => removeLink(link)} className="text-slate-400 hover:text-red-500">
                    <X className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1.5">Additional Notes</label>
          <textarea
            value={form.notes}
            onChange={(e) => updateField("notes", e.target.value)}
            placeholder="Any extra context, warnings, or tips..."
            className="textarea-field"
            rows={2}
          />
        </div>

        <div className="flex justify-end">
          <button type="submit" disabled={loading} className="btn-primary flex items-center gap-2">
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
            Save Solution
          </button>
        </div>
      </form>
    </div>
  );
}
