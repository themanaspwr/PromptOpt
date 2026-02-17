import React, { useState } from 'react';
import axios from 'axios';
import { Sparkles, Terminal, Cpu, CheckCircle, AlertCircle, Loader2, ChevronRight } from 'lucide-react';

const API_URL = 'http://localhost:8000';

const App = () => {
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleOptimize = async () => {
    if (!prompt.trim()) return;
    setLoading(true);
    setError(null);
    setResults(null);
    try {
      const res = await axios.post(`${API_URL}/optimize?original_prompt=${encodeURIComponent(prompt)}`);
      setResults(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to connect to backend");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-100 font-sans p-6 md:p-12">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <header className="flex items-center justify-between mb-12">
          <div className="flex items-center gap-3">
            <div className="bg-blue-600 p-2 rounded-lg">
              <Sparkles className="w-6 h-6 text-white" />
            </div>
            <h1 className="text-3xl font-bold tracking-tight">PromptOpt</h1>
          </div>
          <div className="text-neutral-500 text-sm flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-green-500"></div>
            API Online
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12">
          {/* Input Section */}
          <div className="lg:col-span-5 space-y-6">
            <div className="space-y-2">
              <label className="text-sm font-medium text-neutral-400 uppercase tracking-wider">Target Prompt</label>
              <textarea
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Paste your prompt here (e.g., 'Please write a very long and detailed explanation of how magnets work for a ten year old child...')"
                className="w-full h-64 bg-neutral-900 border border-neutral-800 rounded-xl p-4 text-neutral-200 focus:outline-none focus:ring-2 focus:ring-blue-500/50 transition-all resize-none"
              />
            </div>
            <button
              onClick={handleOptimize}
              disabled={loading || !prompt.trim()}
              className="w-full bg-blue-600 hover:bg-blue-500 disabled:bg-neutral-800 disabled:text-neutral-500 py-4 rounded-xl font-bold flex items-center justify-center gap-2 transition-all shadow-lg shadow-blue-900/10"
            >
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Cpu className="w-5 h-5" />}
              {loading ? "Optimizing..." : "Analyze & Optimize"}
            </button>

            {error && (
              <div className="bg-red-900/20 border border-red-900/50 text-red-400 p-4 rounded-xl flex items-center gap-3">
                <AlertCircle className="w-5 h-5 flex-shrink-0" />
                <span className="text-sm font-medium">{error}</span>
              </div>
            )}
          </div>

          {/* Results Section */}
          <div className="lg:col-span-7">
            {!results && !loading && (
              <div className="h-full border-2 border-dashed border-neutral-800 rounded-2xl flex flex-col items-center justify-center p-12 text-neutral-600">
                <Terminal className="w-12 h-12 mb-4 opacity-20" />
                <p className="text-center italic">Results will appear here after optimization.</p>
              </div>
            )}

            {loading && (
              <div className="h-full bg-neutral-900/50 border border-neutral-800 rounded-2xl flex flex-col items-center justify-center p-12">
                <Loader2 className="w-12 h-12 mb-4 animate-spin text-blue-500" />
                <p className="text-lg font-medium text-neutral-300">Generating variants...</p>
                <p className="text-sm text-neutral-500">Evaluating quality & counting tokens</p>
              </div>
            )}

            {results && (
              <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
                <h3 className="text-sm font-medium text-neutral-400 uppercase tracking-wider">Optimization Results</h3>

                <div className="space-y-4">
                  {results.results.map((variant, idx) => (
                    <div
                      key={variant.variant_id}
                      className={`relative bg-neutral-900 border ${variant.variant_id === results.best_variant_id ? 'border-blue-500/50 ring-1 ring-blue-500/50' : 'border-neutral-800'} rounded-2xl p-6 transition-all hover:border-neutral-700`}
                    >
                      {variant.variant_id === results.best_variant_id && (
                        <div className="absolute -top-3 left-6 px-3 py-1 bg-blue-600 text-white text-[10px] font-bold uppercase rounded-full shadow-lg">
                          Recommended
                        </div>
                      )}

                      <div className="flex justify-between items-start mb-4">
                        <div className="flex items-center gap-3">
                          <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${variant.is_original ? 'bg-neutral-800 text-neutral-400' : 'bg-green-900/30 text-green-400'}`}>
                            {variant.is_original ? "Original" : "Variant"}
                          </span>
                          <div className="flex items-center gap-1.5 text-xs text-neutral-500 font-mono">
                            <Cpu className="w-3 h-3" />
                            {variant.tokens} tokens
                          </div>
                        </div>
                        <div className="text-right">
                          <div className="text-sm font-bold text-blue-400">Score: {(variant.score * 100).toFixed(0)}%</div>
                        </div>
                      </div>

                      <p className="text-sm text-neutral-300 mb-6 leading-relaxed bg-black/30 p-4 rounded-lg border border-white/5 font-mono">
                        {variant.content}
                      </p>

                      <div className="grid grid-cols-3 gap-4">
                        <div className="space-y-1">
                          <div className="text-[10px] uppercase text-neutral-500">Relevance</div>
                          <div className="h-1 bg-neutral-800 rounded-full overflow-hidden">
                            <div className="h-full bg-blue-500" style={{ width: `${variant.relevance * 100}%` }}></div>
                          </div>
                        </div>
                        <div className="space-y-1">
                          <div className="text-[10px] uppercase text-neutral-500">Completeness</div>
                          <div className="h-1 bg-neutral-800 rounded-full overflow-hidden">
                            <div className="h-full bg-blue-500" style={{ width: `${variant.completeness * 100}%` }}></div>
                          </div>
                        </div>
                        <div className="space-y-1">
                          <div className="text-[10px] uppercase text-neutral-500">Clarity</div>
                          <div className="h-1 bg-neutral-800 rounded-full overflow-hidden">
                            <div className="h-full bg-blue-500" style={{ width: `${variant.clarity * 100}%` }}></div>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default App;
