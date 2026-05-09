"use client";

import { useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import { 
  CheckCircle2, Circle, Loader2, AlertTriangle, Bug, Code2, 
  Database, Layout, Shield, FileJson, PlayCircle, RefreshCw
} from "lucide-react";

// Mock data structures matching our backend AppConfigurationPackage
const MOCK_STAGES = [
  { id: "intent", name: "Intent Extraction", icon: FileJson, status: "complete", duration: "1.2s" },
  { id: "design", name: "System Design", icon: Layout, status: "complete", duration: "2.4s" },
  { id: "db", name: "Database Schema", icon: Database, status: "complete", duration: "3.1s" },
  { id: "api", name: "API Generation", icon: Code2, status: "complete", duration: "2.8s" },
  { id: "ui", name: "UI Architecture", icon: Layout, status: "complete", duration: "3.5s" },
  { id: "auth", name: "Auth Schema", icon: Shield, status: "complete", duration: "1.5s" },
  { id: "validation", name: "Validation Engine", icon: CheckCircle2, status: "failed", duration: "0.1s" },
  { id: "repair", name: "Intelligent Repair", icon: RefreshCw, status: "complete", duration: "0.8s" },
  { id: "runtime", name: "Runtime Simulation", icon: PlayCircle, status: "complete", duration: "0.4s" },
];

const MOCK_REPORTS = {
  validation: {
    is_valid: false,
    issues: [
      { rule_name: "api_fields_in_db", severity: "ERROR", message: "Endpoint uses hallucinated field 'ghost' not found in table 'users'.", location: "API Schema -> POST /api/users" }
    ]
  },
  repair: {
    actions_taken: [
      { action_type: "ADD_DB_FIELD", target_schema: "DatabaseSchema", description: "Deterministically auto-injected missing field 'ghost' into table 'users'", confidence_score: 1.0 }
    ]
  },
  runtime: {
    executable: true,
    compilation_errors: [],
    simulated_db_models: ["users"],
    simulated_api_routes: ["GET /api/users", "POST /api/users"],
    simulated_frontend_pages: ["Dashboard (/dashboard)"]
  }
};

export default function Dashboard() {
  const searchParams = useSearchParams();
  const query = searchParams.get("q") || "No query provided";
  
  const [activeTab, setActiveTab] = useState("pipeline");
  const [loading, setLoading] = useState(true);

  // Simulate loading compilation
  useEffect(() => {
    const timer = setTimeout(() => {
      setLoading(false);
    }, 2000);
    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="flex flex-col h-[90vh]">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-neutral-800 pb-6 mb-6">
        <div>
          <h1 className="text-2xl font-bold text-white mb-2">Compilation Dashboard</h1>
          <p className="text-neutral-400 text-sm max-w-3xl truncate">Prompt: {query}</p>
        </div>
        <div className="flex space-x-2">
          {["pipeline", "json", "reports", "runtime"].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-4 py-2 rounded-lg text-sm font-medium capitalize transition-colors ${
                activeTab === tab 
                  ? "bg-indigo-500/10 text-indigo-400 border border-indigo-500/20" 
                  : "bg-neutral-900 text-neutral-400 hover:text-white border border-transparent hover:border-neutral-700"
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="flex-1 flex flex-col items-center justify-center text-neutral-400">
          <Loader2 className="w-10 h-10 animate-spin mb-4 text-indigo-500" />
          <p className="text-lg">Compiling application architecture...</p>
        </div>
      ) : (
        <div className="flex-1 overflow-y-auto pr-2">
          
          {/* TAB: PIPELINE */}
          {activeTab === "pipeline" && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {MOCK_STAGES.map((stage, i) => {
                const Icon = stage.icon;
                return (
                  <div key={i} className="bg-neutral-900 border border-neutral-800 rounded-xl p-5 flex items-start space-x-4">
                    <div className={`p-3 rounded-lg ${
                      stage.status === 'complete' ? 'bg-emerald-500/10 text-emerald-400' :
                      stage.status === 'failed' ? 'bg-red-500/10 text-red-400' : 'bg-neutral-800 text-neutral-400'
                    }`}>
                      <Icon className="w-6 h-6" />
                    </div>
                    <div className="flex-1">
                      <h3 className="font-semibold text-white mb-1">{stage.name}</h3>
                      <div className="flex items-center justify-between">
                        <span className="text-sm text-neutral-500 capitalize">{stage.status}</span>
                        <span className="text-xs text-neutral-600 font-mono">{stage.duration}</span>
                      </div>
                    </div>
                  </div>
                )
              })}
            </div>
          )}

          {/* TAB: JSON VIEWERS */}
          {activeTab === "json" && (
            <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
              <h2 className="text-lg font-semibold text-white mb-4">Generated Configuration</h2>
              <pre className="bg-neutral-950 p-4 rounded-lg overflow-x-auto text-sm font-mono text-emerald-400 border border-neutral-800">
                {JSON.stringify({ intent: { app_name: "MockApp" }, db_schema: { tables: ["users"] } }, null, 2)}
              </pre>
            </div>
          )}

          {/* TAB: REPORTS */}
          {activeTab === "reports" && (
            <div className="space-y-6">
              {/* Validation Report */}
              <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
                <div className="flex items-center space-x-3 mb-4">
                  <AlertTriangle className="text-red-400 w-6 h-6" />
                  <h2 className="text-lg font-semibold text-white">Validation Engine Output</h2>
                </div>
                <div className="space-y-3">
                  {MOCK_REPORTS.validation.issues.map((issue, idx) => (
                    <div key={idx} className="bg-red-500/5 border border-red-500/20 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-red-400 font-mono text-xs">{issue.rule_name}</span>
                        <span className="text-red-400 font-bold text-xs">{issue.severity}</span>
                      </div>
                      <p className="text-sm text-neutral-200 mb-1">{issue.message}</p>
                      <p className="text-xs text-neutral-500 font-mono">{issue.location}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Repair Report */}
              <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
                <div className="flex items-center space-x-3 mb-4">
                  <RefreshCw className="text-indigo-400 w-6 h-6" />
                  <h2 className="text-lg font-semibold text-white">Repair Engine Actions</h2>
                </div>
                <div className="space-y-3">
                  {MOCK_REPORTS.repair.actions_taken.map((action, idx) => (
                    <div key={idx} className="bg-indigo-500/5 border border-indigo-500/20 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-indigo-400 font-mono text-xs">{action.action_type}</span>
                        <span className="text-indigo-400 font-mono text-xs">Score: {action.confidence_score}</span>
                      </div>
                      <p className="text-sm text-neutral-200 mb-1">{action.description}</p>
                      <p className="text-xs text-neutral-500 font-mono">{action.target_schema}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* TAB: RUNTIME */}
          {activeTab === "runtime" && (
            <div className="bg-neutral-900 border border-neutral-800 rounded-xl p-6">
              <div className="flex items-center space-x-3 mb-6">
                <PlayCircle className="text-emerald-400 w-6 h-6" />
                <h2 className="text-lg font-semibold text-white">Runtime Execution Simulator</h2>
                {MOCK_REPORTS.runtime.executable && (
                  <span className="px-3 py-1 bg-emerald-500/20 text-emerald-400 text-xs font-semibold rounded-full border border-emerald-500/30">
                    EXECUTABLE
                  </span>
                )}
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="bg-neutral-950 rounded-lg p-4 border border-neutral-800">
                  <h4 className="text-xs font-bold text-neutral-500 uppercase tracking-wider mb-3">DB Models Loaded</h4>
                  <ul className="space-y-2">
                    {MOCK_REPORTS.runtime.simulated_db_models.map(m => (
                      <li key={m} className="text-sm text-neutral-300 font-mono flex items-center space-x-2">
                        <CheckCircle2 className="w-4 h-4 text-emerald-500" /> <span>{m}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="bg-neutral-950 rounded-lg p-4 border border-neutral-800">
                  <h4 className="text-xs font-bold text-neutral-500 uppercase tracking-wider mb-3">API Routes Mounted</h4>
                  <ul className="space-y-2">
                    {MOCK_REPORTS.runtime.simulated_api_routes.map(r => (
                      <li key={r} className="text-sm text-neutral-300 font-mono flex items-center space-x-2">
                        <CheckCircle2 className="w-4 h-4 text-emerald-500" /> <span>{r}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="bg-neutral-950 rounded-lg p-4 border border-neutral-800">
                  <h4 className="text-xs font-bold text-neutral-500 uppercase tracking-wider mb-3">UI Pages Generated</h4>
                  <ul className="space-y-2">
                    {MOCK_REPORTS.runtime.simulated_frontend_pages.map(p => (
                      <li key={p} className="text-sm text-neutral-300 font-mono flex items-center space-x-2">
                        <CheckCircle2 className="w-4 h-4 text-emerald-500" /> <span>{p}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

            </div>
          )}

        </div>
      )}
    </div>
  );
}
