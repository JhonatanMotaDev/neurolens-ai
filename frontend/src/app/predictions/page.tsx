"use client";

import { useEffect, useState } from "react";
import { api, EEGFile, Prediction } from "@/lib/api";

export default function PredictionsPage() {
  const [files, setFiles] = useState<EEGFile[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [latest, setLatest] = useState<Prediction | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.listEeg().then((r) => setFiles(r.items));
    api.listPredictions().then((r) => setPredictions(r.items));
  }, []);

  async function runInference() {
    if (!selectedId) return;
    setLoading(true);
    try {
      const pred = await api.runInference(selectedId);
      setLatest(pred);
      const list = await api.listPredictions();
      setPredictions(list.items);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-8">
      <header>
        <h2 className="text-2xl font-bold">Predictions</h2>
        <p className="mt-1 text-slate-400">
          Run inference with the active model and view confidence scores
        </p>
      </header>

      <div className="card max-w-md space-y-4">
        <div>
          <label className="mb-1 block text-sm text-slate-400">Select EEG file</label>
          <select
            className="input"
            value={selectedId ?? ""}
            onChange={(e) => setSelectedId(Number(e.target.value))}
          >
            <option value="">—</option>
            {files.map((f) => (
              <option key={f.id} value={f.id}>
                {f.original_filename}
              </option>
            ))}
          </select>
        </div>
        <button
          className="btn-primary"
          disabled={!selectedId || loading}
          onClick={runInference}
        >
          {loading ? "Running..." : "Run Inference"}
        </button>
      </div>

      {latest && (
        <section className="card max-w-lg">
          <h3 className="mb-4 text-lg font-semibold">Latest Result</h3>
          <p className="text-3xl font-bold text-white">{latest.predicted_label}</p>
          <p className="mt-2 text-slate-400">
            Confidence: {(latest.confidence * 100).toFixed(1)}%
          </p>
          {latest.probabilities && (
            <ul className="mt-4 space-y-1 text-sm">
              {Object.entries(latest.probabilities).map(([cls, prob]) => (
                <li key={cls} className="flex justify-between">
                  <span>{cls}</span>
                  <span>{(prob * 100).toFixed(1)}%</span>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}

      <section className="card">
        <h3 className="mb-4 text-lg font-semibold">Prediction History</h3>
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-white/5 text-slate-400">
              <th className="pb-3">File ID</th>
              <th className="pb-3">Label</th>
              <th className="pb-3">Confidence</th>
              <th className="pb-3">Date</th>
            </tr>
          </thead>
          <tbody>
            {predictions.map((p) => (
              <tr key={p.id} className="border-b border-white/5">
                <td className="py-2">#{p.eeg_file_id}</td>
                <td className="py-2 font-medium text-white">{p.predicted_label}</td>
                <td className="py-2">{(p.confidence * 100).toFixed(1)}%</td>
                <td className="py-2 text-slate-400">
                  {new Date(p.created_at).toLocaleString()}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
