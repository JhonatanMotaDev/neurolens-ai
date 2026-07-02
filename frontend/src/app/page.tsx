"use client";

import { useEffect, useState } from "react";
import { api, EEGFile, Prediction, TrainedModel } from "@/lib/api";

export default function DashboardPage() {
  const [eegCount, setEegCount] = useState(0);
  const [labeledCount, setLabeledCount] = useState(0);
  const [models, setModels] = useState<TrainedModel[]>([]);
  const [recentPredictions, setRecentPredictions] = useState<Prediction[]>([]);
  const [health, setHealth] = useState<string>("checking...");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [healthRes, eegRes, modelsRes, predRes] = await Promise.all([
          api.health(),
          api.listEeg(),
          api.listModels(),
          api.listPredictions(),
        ]);
        setHealth(healthRes.status);
        setEegCount(eegRes.total);
        setLabeledCount(eegRes.items.filter((f: EEGFile) => f.label).length);
        setModels(modelsRes);
        setRecentPredictions(predRes.items.slice(0, 5));
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to connect to API");
      }
    }
    load();
  }, []);

  const activeModel = models.find((m) => m.is_active);

  return (
    <div className="space-y-8">
      <header>
        <h2 className="text-2xl font-bold">Dashboard</h2>
        <p className="mt-1 text-slate-400">
          Overview of EEG datasets, models, and screening predictions
        </p>
      </header>

      {error && (
        <div className="rounded-lg border border-red-500/50 bg-red-900/20 p-4 text-red-300">
          API: {error}. Ensure the backend is running at{" "}
          {process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1"}.
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="API Status" value={health} />
        <StatCard label="EEG Files" value={String(eegCount)} />
        <StatCard label="Labeled Files" value={String(labeledCount)} />
        <StatCard
          label="Active Model"
          value={activeModel?.name ?? "None"}
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card">
          <h3 className="mb-4 text-lg font-semibold">Quick Start</h3>
          <ol className="list-inside list-decimal space-y-2 text-sm text-slate-300">
            <li>Upload EEG files (.edf, .set) with clinical labels</li>
            <li>Train a classifier on labeled data</li>
            <li>Activate the best model</li>
            <li>Run inference on new recordings</li>
          </ol>
        </section>

        <section className="card">
          <h3 className="mb-4 text-lg font-semibold">Recent Predictions</h3>
          {recentPredictions.length === 0 ? (
            <p className="text-sm text-slate-400">No predictions yet.</p>
          ) : (
            <ul className="space-y-2">
              {recentPredictions.map((p) => (
                <li
                  key={p.id}
                  className="flex items-center justify-between rounded-lg bg-slate-900/50 px-3 py-2 text-sm"
                >
                  <span>File #{p.eeg_file_id}</span>
                  <span className="font-medium text-neuro-500">{p.predicted_label}</span>
                  <span className="text-slate-400">
                    {(p.confidence * 100).toFixed(1)}%
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="card">
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-bold capitalize">{value}</p>
    </div>
  );
}
