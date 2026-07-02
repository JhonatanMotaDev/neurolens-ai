import numpy as np
from scipy import signal

from ml.config import FeatureConfig, PreprocessingConfig
from ml.preprocessing.loader import load_eeg_raw
from ml.preprocessing.pipeline import preprocess_raw


def _bandpower(data: np.ndarray, sfreq: float, band: tuple[float, float]) -> float:
    freqs, psd = signal.welch(data, fs=sfreq, nperseg=min(256, len(data)))
    idx = np.logical_and(freqs >= band[0], freqs <= band[1])
    if not np.any(idx):
        return 0.0
    return float(np.trapezoid(psd[idx], freqs[idx]))


def extract_features_from_raw(
    raw,
    config: FeatureConfig | None = None,
    preprocessing_config: PreprocessingConfig | None = None,
) -> np.ndarray:
    config = config or FeatureConfig()
    preprocessing_config = preprocessing_config or PreprocessingConfig()
    raw = preprocess_raw(raw, config=preprocessing_config)
    sfreq = float(raw.info["sfreq"])
    data = raw.get_data()

    n_ch = min(data.shape[0], config.max_channels_for_features)
    data = data[:n_ch]

    features: list[float] = []
    for ch_idx in range(n_ch):
        ch_data = data[ch_idx]
        if config.band_powers:
            for band in config.bands.values():
                features.append(_bandpower(ch_data, sfreq, band))
        features.append(float(np.std(ch_data)))
        features.append(float(np.mean(np.abs(ch_data))))

    if config.use_channel_mean:
        mean_ch = np.mean(data, axis=0)
        for band in config.bands.values():
            features.append(_bandpower(mean_ch, sfreq, band))

    return np.array(features, dtype=np.float64)


def extract_features(
    file_path: str,
    config: FeatureConfig | None = None,
    preprocessing_config: PreprocessingConfig | None = None,
) -> np.ndarray:
    raw = load_eeg_raw(file_path)
    return extract_features_from_raw(raw, config, preprocessing_config)
