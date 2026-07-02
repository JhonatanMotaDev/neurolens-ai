"use client";

import { useEffect, useState } from "react";
import { api, EEGFile, EEGMetadata } from "@/lib/api";

export default function DatasetsPage() {
  const [files, setFiles] = useState<EEGFile[]>([]);
  const [labelEdits, setLabelEdits] = useState<Record<number, string>>({});
  const [metadata, setMetadata] = useState<EEGMetadata | null>(null);
  const [loading, setLoading] = useState(true);

  async function refresh() {
    setLoading(true);
    try {
      const res = await api.listEeg();
      setFiles(res.items);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  async function saveLabel(id: number) {
    const label = labelEdits[id];
    if (!label) return;
    await api.updateLabel(id, label);
    await refresh();
  }

  async function viewMetadata(id: number) {
    const meta = await api.getEegMetadata(id);
    setMetadata(meta);
  }

  return (
    <div className="space-y-6">
      <header>
        <h2 className="text-2xl font-bold">Datasets</h2>
        <p className="mt-1 text-slate-400">Manage uploaded EEG files and labels</p>
      </header>

      {loading ? (
        <p className="text-slate-400">Loading...</p>
      ) : (
        <div className="card overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-700 text-slate-400">
                <th className="pb-3 pr-4">File</th>
                <th className="pb-3 pr-4">Format</th>
                <th className="pb-3 pr-4">Channels</th>
                <th className="pb-3 pr-4">Duration</th>
                <th className="pb-3 pr-4">Label</th>
                <th className="pb-3">Actions</th>
              </tr>
            </thead>
            <tbody>
              {files.map((f) => (
                <tr key={f.id} className="border-b border-slate-800">
                  <td className="py-3 pr-4">{f.original_filename}</td>
                  <td className="py-3 pr-4 uppercase">{f.file_format}</td>
                  <td className="py-3 pr-4">{f.n_channels ?? "—"}</td>
                  <td className="py-3 pr-4">
                    {f.duration_seconds ? `${f.duration_seconds.toFixed(1)}s` : "—"}
                  </td>
                  <td className="py-3 pr-4">
                    <div className="flex gap-2">
                      <input
                        className="input max-w-[140px]"
                        defaultValue={f.label ?? ""}
                        onChange={(e) =>
                          setLabelEdits((prev) => ({ ...prev, [f.id]: e.target.value }))
                        }
                      />
                      <button
                        className="btn-secondary text-xs"
                        onClick={() => saveLabel(f.id)}
                      >
                        Save
                      </button>
                    </div>
                  </td>
                  <td className="py-3">
                    <button
                      className="text-neuro-500 hover:underline"
                      onClick={() => viewMetadata(f.id)}
                    >
                      Metadata
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {metadata && (
        <section className="card">
          <h3 className="mb-4 text-lg font-semibold">
            Metadata — File #{metadata.eeg_file_id}
          </h3>
          <div className="mb-4 grid gap-2 text-sm sm:grid-cols-3">
            <p>Sampling rate: {metadata.sampling_rate_hz} Hz</p>
            <p>Channels: {metadata.n_channels}</p>
            <p>Duration: {metadata.duration_seconds?.toFixed(1)} s</p>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="text-slate-400">
                  <th className="pr-4 pb-2">Channel</th>
                  <th className="pr-4 pb-2">Mean (µV)</th>
                  <th className="pr-4 pb-2">Std (µV)</th>
                  <th className="pb-2">Range (µV)</th>
                </tr>
              </thead>
              <tbody>
                {metadata.channel_stats.map((ch) => (
                  <tr key={ch.channel} className="border-t border-slate-800">
                    <td className="py-2 pr-4">{ch.channel}</td>
                    <td className="py-2 pr-4">{ch.mean_uv.toFixed(2)}</td>
                    <td className="py-2 pr-4">{ch.std_uv.toFixed(2)}</td>
                    <td className="py-2">
                      {ch.min_uv.toFixed(1)} — {ch.max_uv.toFixed(1)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}
