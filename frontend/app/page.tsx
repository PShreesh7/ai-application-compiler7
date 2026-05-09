"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Sparkles, ArrowRight, Loader2 } from "lucide-react";

export default function Home() {
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) return;
    
    setLoading(true);
    
    // In a real app we'd POST to our FastAPI backend here.
    // For now, we simulate the request and navigate to dashboard with the prompt in URL or state.
    // We'll pass it via URL query for simplicity in this MVP.
    setTimeout(() => {
        router.push(`/dashboard?q=${encodeURIComponent(prompt)}`);
    }, 500);
  };

  return (
    <div className="min-h-[80vh] flex flex-col items-center justify-center">
      <div className="text-center mb-12">
        <div className="inline-flex items-center justify-center p-3 bg-indigo-500/10 text-indigo-400 rounded-full mb-6">
          <Sparkles className="w-8 h-8" />
        </div>
        <h1 className="text-5xl font-bold tracking-tight mb-4">
          AI Application Compiler
        </h1>
        <p className="text-xl text-neutral-400 max-w-2xl mx-auto">
          Describe your application intent in plain English. Our 9-stage pipeline will architect the system, database, API, and UI in seconds.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="w-full max-w-3xl">
        <div className="relative flex items-center">
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Build a CRM for real estate agents with contacts, property listings, and premium analytics..."
            className="w-full bg-neutral-900 border border-neutral-800 rounded-2xl p-6 pr-24 text-lg text-neutral-100 placeholder:text-neutral-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 resize-none h-40"
            onKeyDown={(e) => {
                if(e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSubmit(e);
                }
            }}
          />
          <button
            type="submit"
            disabled={loading || !prompt.trim()}
            className="absolute bottom-6 right-6 p-3 bg-indigo-600 hover:bg-indigo-500 disabled:bg-neutral-800 disabled:text-neutral-500 text-white rounded-xl transition-colors flex items-center justify-center"
          >
            {loading ? <Loader2 className="w-6 h-6 animate-spin" /> : <ArrowRight className="w-6 h-6" />}
          </button>
        </div>
      </form>
    </div>
  );
}
