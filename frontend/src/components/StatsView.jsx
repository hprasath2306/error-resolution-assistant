import { useState, useEffect } from "react";
import { Loader2, BookOpen, Search, ThumbsUp, TrendingUp } from "lucide-react";
import { api } from "../api";

export default function StatsView() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getStats().then(setStats).catch(() => setStats(null)).finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
      </div>
    );
  }

  if (!stats) {
    return <p className="text-center text-slate-500 py-10">Failed to load stats.</p>;
  }

  const cards = [
    { label: "Total Solutions", value: stats.total_solutions, icon: BookOpen, color: "bg-indigo-50 text-indigo-600" },
    { label: "Total Searches", value: stats.total_searches, icon: Search, color: "bg-emerald-50 text-emerald-600" },
    { label: "Total Ratings", value: stats.total_ratings, icon: ThumbsUp, color: "bg-amber-50 text-amber-600" },
    { label: "Helpfulness Rate", value: `${stats.avg_helpfulness}%`, icon: TrendingUp, color: "bg-violet-50 text-violet-600" },
  ];

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold text-slate-900 mb-2">Dashboard</h2>
        <p className="text-slate-600">Knowledge base analytics and performance metrics.</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="card flex items-center gap-4">
            <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${color}`}>
              <Icon className="w-6 h-6" />
            </div>
            <div>
              <p className="text-2xl font-bold text-slate-900">{value}</p>
              <p className="text-sm text-slate-500">{label}</p>
            </div>
          </div>
        ))}
      </div>

      {stats.top_categories?.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">Top Categories</h3>
          <div className="space-y-3">
            {stats.top_categories.map(({ category, count }) => (
              <div key={category} className="flex items-center gap-3">
                <span className="text-sm font-medium text-slate-700 capitalize w-32">{category}</span>
                <div className="flex-1 bg-slate-100 rounded-full h-3 overflow-hidden">
                  <div
                    className="bg-indigo-500 h-full rounded-full transition-all"
                    style={{ width: `${(count / stats.total_solutions) * 100}%` }}
                  />
                </div>
                <span className="text-sm text-slate-500 w-8 text-right">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
