from pathlib import Path
from typing import Any

import mne


def load_eeg_raw(file_path: str | Path) -> mne.io.BaseRaw:
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".edf":
        raw = mne.io.read_raw_edf(path, preload=True, verbose=False)
    elif suffix == ".set":
        raw = mne.io.read_raw_eeglab(path, preload=True, verbose=False)
    else:
        raise ValueError(f"Unsupported EEG format: {suffix}")

    return raw


def extract_metadata(raw: mne.io.BaseRaw) -> dict[str, Any]:
    duration = float(raw.n_times / raw.info["sfreq"])
    ch_names = raw.ch_names[:64]
    return {
        "sampling_rate_hz": float(raw.info["sfreq"]),
        "n_channels": len(raw.ch_names),
        "duration_seconds": duration,
        "channel_names": ch_names,
    }
