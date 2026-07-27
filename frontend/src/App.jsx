import { useState } from "react";
import { Search, PlusCircle, BarChart3, Database, Sparkles } from "lucide-react";
import SearchView from "./components/SearchView";
import AddSolutionView from "./components/AddSolutionView";
import BrowseView from "./components/BrowseView";
import StatsView from "./components/StatsView";

const NAV_ITEMS = [
  { id: "search", label: "Search", icon: Search },
  { id: "add", label: "Add Solution", icon: PlusCircle },
  { id: "browse", label: "Browse", icon: Database },
  { id: "stats", label: "Dashboard", icon: BarChart3 },
];

export default function App() {
  const [activeView, setActiveView] = useState("search");

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 bg-indigo-600 rounded-lg flex items-center justify-center">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-lg font-bold text-slate-900">ErrorResolve AI</h1>
                <p className="text-xs text-slate-500 -mt-0.5">Enterprise Error Resolution</p>
              </div>
            </div>
            <nav className="flex items-center gap-1">
              {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
                <button
                  key={id}
                  onClick={() => setActiveView(id)}
                  className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                    activeView === id
                      ? "bg-indigo-50 text-indigo-700"
                      : "text-slate-600 hover:bg-slate-100"
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span className="hidden sm:inline">{label}</span>
                </button>
              ))}
            </nav>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 w-full">
        {activeView === "search" && <SearchView />}
        {activeView === "add" && <AddSolutionView onSuccess={() => setActiveView("browse")} />}
        {activeView === "browse" && <BrowseView />}
        {activeView === "stats" && <StatsView />}
      </main>

      <footer className="bg-white border-t border-slate-200 py-4">
        <div className="max-w-7xl mx-auto px-4 text-center text-sm text-slate-500">
          Powered by Google Gemini AI &bull; Built for enterprise error resolution
        </div>
      </footer>
    </div>
  );
}
