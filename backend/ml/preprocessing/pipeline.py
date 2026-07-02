import mne
import numpy as np

from ml.config import PreprocessingConfig


def preprocess_raw(
    raw: mne.io.BaseRaw,
    *,
    config: PreprocessingConfig | None = None,
) -> mne.io.BaseRaw:
    """Standard preprocessing: filter, optional notch, optional resample."""
    config = config or PreprocessingConfig()
    raw = raw.copy()
    raw.filter(l_freq=config.l_freq, h_freq=config.h_freq, verbose=False)

    if config.notch_freq:
        raw.notch_filter(freqs=config.notch_freq, verbose=False)

    if config.resample_hz and raw.info["sfreq"] != config.resample_hz:
        raw.resample(config.resample_hz, verbose=False)

    if config.reference == "average":
        raw.set_eeg_reference("average", projection=False, verbose=False)
    elif config.reference:
        raw.set_eeg_reference(config.reference, projection=False, verbose=False)

    return raw


def get_channel_statistics(raw: mne.io.BaseRaw, max_channels: int = 16) -> list[dict]:
    """Per-channel summary stats for dashboard visualization."""
    data, _ = raw[:, : min(raw.n_times, int(raw.info["sfreq"] * 10))]
    stats = []
    for idx, ch_name in enumerate(raw.ch_names[:max_channels]):
        ch_data = data[idx]
        stats.append(
            {
                "channel": ch_name,
                "mean_uv": float(np.mean(ch_data) * 1e6),
                "std_uv": float(np.std(ch_data) * 1e6),
                "min_uv": float(np.min(ch_data) * 1e6),
                "max_uv": float(np.max(ch_data) * 1e6),
            }
        )
    return stats
