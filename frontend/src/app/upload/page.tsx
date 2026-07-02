"use client";

import { FormEvent, useState } from "react";
import { api } from "@/lib/api";

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [label, setLabel] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!file) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const uploaded = await api.uploadEeg(file, label || undefined);
      setResult(
        `Uploaded ${uploaded.original_filename} — ${uploaded.n_channels} channels, ${uploaded.sampling_rate_hz} Hz`
      );
      setFile(null);
      setLabel("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-xl space-y-6">
      <header>
        <h2 className="text-2xl font-bold">Upload EEG</h2>
        <p className="mt-1 text-slate-400">Supported formats: .edf, .set</p>
      </header>

      <form onSubmit={handleSubmit} className="card space-y-4">
        <div>
          <label className="mb-1 block text-sm text-slate-400">EEG File</label>
          <input
            type="file"
            accept=".edf,.set"
            className="input"
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            required
          />
        </div>
        <div>
          <label className="mb-1 block text-sm text-slate-400">
            Label (optional — assign now or later)
          </label>
          <input
            className="input"
            placeholder="e.g. control, mci, alzheimer"
            value={label}
            onChange={(e) => setLabel(e.target.value)}
          />
        </div>
        <button type="submit" className="btn-primary w-full" disabled={loading || !file}>
          {loading ? "Uploading..." : "Upload"}
        </button>
      </form>

      {result && (
        <div className="rounded-lg border border-green-500/50 bg-green-900/20 p-4 text-green-300">
          {result}
        </div>
      )}
      {error && (
        <div className="rounded-lg border border-red-500/50 bg-red-900/20 p-4 text-red-300">
          {error}
        </div>
      )}
    </div>
  );
}
