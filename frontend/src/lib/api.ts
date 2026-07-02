const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export type Paginated<T> = {
  items: T[];
  total: number;
  page: number;
  page_size: number;
};

export type EEGFile = {
  id: number;
  original_filename: string;
  file_format: string;
  label: string | null;
  sampling_rate_hz: number | null;
  n_channels: number | null;
  duration_seconds: number | null;
  created_at: string;
};

export type EEGFileDetail = EEGFile & {
  filename: string;
  file_size_bytes: number;
  subject_id: string | null;
  channel_names: string[] | null;
  metadata: Record<string, unknown> | null;
  updated_at: string;
};

export type TrainingSession = {
  id: number;
  name: string;
  status: string;
  classifier_type: string;
  metrics: Record<string, unknown> | null;
  n_samples: number | null;
  error_message: string | null;
  created_at: string;
};

export type TrainedModel = {
  id: number;
  name: string;
  classifier_type: string;
  metrics: Record<string, unknown> | null;
  is_active: boolean;
  created_at: string;
};

export type Prediction = {
  id: number;
  eeg_file_id: number;
  predicted_label: string;
  confidence: number;
  probabilities: Record<string, number> | null;
  created_at: string;
};

export type EEGMetadata = {
  eeg_file_id: number;
  sampling_rate_hz: number | null;
  n_channels: number | null;
  duration_seconds: number | null;
  channel_names: string[];
  channel_stats: Array<{
    channel: string;
    mean_uv: number;
    std_uv: number;
    min_uv: number;
    max_uv: number;
  }>;
};

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      ...(options?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Request failed");
  }
  return res.json();
}

export const api = {
  health: () => request<{ status: string; version: string }>("/health"),

  listEeg: (page = 1) =>
    request<Paginated<EEGFile>>(`/eeg?page=${page}&page_size=50`),

  uploadEeg: (file: File, label?: string) => {
    const form = new FormData();
    form.append("file", file);
    if (label) form.append("label", label);
    return request<EEGFileDetail>("/eeg", { method: "POST", body: form });
  },

  updateLabel: (id: number, label: string) =>
    request<EEGFileDetail>(`/eeg/${id}/label`, {
      method: "PATCH",
      body: JSON.stringify({ label }),
    }),

  getEegMetadata: (id: number) => request<EEGMetadata>(`/eeg/${id}/metadata`),

  startTraining: (name: string, classifier_type = "random_forest") =>
    request<TrainingSession>("/training", {
      method: "POST",
      body: JSON.stringify({ name, classifier_type, min_samples_per_class: 2 }),
    }),

  listTraining: () => request<Paginated<TrainingSession>>("/training?page_size=20"),

  listModels: () => request<TrainedModel[]>("/models"),

  activateModel: (id: number) =>
    request<TrainedModel>(`/models/${id}/activate`, { method: "POST" }),

  runInference: (eeg_file_id: number) =>
    request<Prediction>("/predictions/infer", {
      method: "POST",
      body: JSON.stringify({ eeg_file_id }),
    }),

  listPredictions: () =>
    request<Paginated<Prediction>>("/predictions?page_size=50"),
};
