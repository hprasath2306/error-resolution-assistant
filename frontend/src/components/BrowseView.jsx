import { useState, useEffect } from "react";
import { Loader2, Database, RefreshCw } from "lucide-react";
import { api } from "../api";
import SolutionCard from "./SolutionCard";

export default function BrowseView() {
  const [solutions, setSolutions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [seeding, setSeeding] = useState(false);
  const [filter, setFilter] = useState("");

  const load = async () => {
    setLoading(true);
    try {
      const data = await api.getSolutions();
      setSolutions(data);
    } catch {
      setSolutions([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const handleSeed = async () => {
    setSeeding(true);
    try {
      await api.seedData();
      await load();
    } catch {
      // silently fail
    } finally {
      setSeeding(false);
    }
  };

  const filtered = solutions.filter((s) => {
    if (!filter) return true;
    const term = filter.toLowerCase();
    return (
      s.error_message.toLowerCase().includes(term) ||
      s.category?.toLowerCase().includes(term) ||
      s.language?.toLowerCase().includes(term) ||
      s.framework?.toLowerCase().includes(term) ||
      s.keywords?.some((k) => k.toLowerCase().includes(term))
    );
  });

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Knowledge Base</h2>
          <p className="text-slate-600">{solutions.length} solutions stored</p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={load} className="btn-secondary flex items-center gap-1">
            <RefreshCw className="w-4 h-4" /> Refresh
          </button>
          {solutions.length === 0 && (
            <button onClick={handleSeed} disabled={seeding} className="btn-primary flex items-center gap-2">
              {seeding ? <Loader2 className="w-4 h-4 animate-spin" /> : <Database className="w-4 h-4" />}
              Load Sample Data
            </button>
          )}
        </div>
      </div>

      <input
        value={filter}
        onChange={(e) => setFilter(e.target.value)}
        placeholder="Filter solutions by keyword, language, category..."
        className="input-field max-w-md"
      />

      {filtered.length === 0 ? (
        <div className="text-center py-16">
          <Database className="w-12 h-12 text-slate-300 mx-auto mb-4" />
          <p className="text-slate-600 mb-4">No solutions found.</p>
          <button onClick={handleSeed} disabled={seeding} className="btn-primary">
            {seeding ? "Loading..." : "Load Sample Data"}
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          {filtered.map((sol) => (
            <SolutionCard key={sol.id} solution={sol} />
          ))}
        </div>
      )}
    </div>
  );
}
