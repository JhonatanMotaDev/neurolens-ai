"use client";

import { FormEvent, useEffect, useState } from "react";
import { api, TrainedModel, TrainingSession } from "@/lib/api";

export default function TrainingPage() {
  const [sessions, setSessions] = useState<TrainingSession[]>([]);
  const [models, setModels] = useState<TrainedModel[]>([]);
  const [name, setName] = useState("");
  const [classifier, setClassifier] = useState("random_forest");
  const [loading, setLoading] = useState(false);

  async function refresh() {
    const [t, m] = await Promise.all([api.listTraining(), api.listModels()]);
    setSessions(t.items);
    setModels(m);
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleTrain(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      await api.startTraining(name, classifier);
      setName("");
      await refresh();
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-8">
      <header>
        <h2 className="text-2xl font-bold">Model Training</h2>
        <p className="mt-1 text-slate-400">
          Train on labeled EEG files (minimum 2 samples per class)
        </p>
      </header>

      <form onSubmit={handleTrain} className="card max-w-md space-y-4">
        <div>
          <label className="mb-1 block text-sm text-slate-400">Session name</label>
          <input
            className="input"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="baseline-v1"
            required
          />
        </div>
        <div>
          <label className="mb-1 block text-sm text-slate-400">Classifier</label>
          <select
            className="input"
            value={classifier}
            onChange={(e) => setClassifier(e.target.value)}
          >
            <option value="random_forest">Random Forest</option>
            <option value="svm">SVM</option>
            <option value="logistic">Logistic Regression</option>
          </select>
        </div>
        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? "Training..." : "Start Training"}
        </button>
      </form>

      <section className="card">
        <h3 className="mb-4 text-lg font-semibold">Trained Models</h3>
        <ul className="space-y-2">
          {models.map((m) => (
            <li
              key={m.id}
              className="flex items-center justify-between rounded-lg bg-slate-900/50 px-4 py-3"
            >
              <div>
                <span className="font-medium">{m.name}</span>
                <span className="ml-2 text-xs text-slate-400">{m.classifier_type}</span>
                {m.is_active && (
                  <span className="ml-2 rounded bg-neuro-600/30 px-2 py-0.5 text-xs text-neuro-500">
                    active
                  </span>
                )}
              </div>
              {!m.is_active && (
                <button
                  className="btn-secondary text-sm"
                  onClick={() => api.activateModel(m.id).then(refresh)}
                >
                  Activate
                </button>
              )}
            </li>
          ))}
        </ul>
      </section>

      <section className="card">
        <h3 className="mb-4 text-lg font-semibold">Training History</h3>
        <ul className="space-y-2 text-sm">
          {sessions.map((s) => (
            <li key={s.id} className="rounded-lg bg-slate-900/50 px-4 py-3">
              <div className="flex justify-between">
                <span>{s.name}</span>
                <span
                  className={
                    s.status === "completed"
                      ? "text-green-400"
                      : s.status === "failed"
                        ? "text-red-400"
                        : "text-yellow-400"
                  }
                >
                  {s.status}
                </span>
              </div>
              {s.metrics && (
                <p className="mt-1 text-slate-400">
                  Accuracy: {String((s.metrics as { accuracy?: number }).accuracy ?? "—")}
                </p>
              )}
              {s.error_message && (
                <p className="mt-1 text-red-400">{s.error_message}</p>
              )}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
