from pathlib import Path
from typing import Any

import numpy as np

from ml.config import FeatureConfig, PreprocessingConfig
from ml.feature_extraction.extractor import extract_features
from ml.training.trainer import load_model_bundle


def predict_from_file(
    model_path: str | Path,
    eeg_file_path: str | Path,
) -> dict[str, Any]:
    bundle = load_model_bundle(Path(model_path))
    pipeline = bundle["pipeline"]
    label_encoder = bundle["label_encoder"]
    feature_config = FeatureConfig.from_dict(bundle["feature_config"])
    preprocessing_config = PreprocessingConfig.from_dict(
        bundle.get("preprocessing_config")
    )

    features = extract_features(
        str(eeg_file_path), feature_config, preprocessing_config
    )
    X = features.reshape(1, -1)

    predicted_idx = int(pipeline.predict(X)[0])
    predicted_label = str(label_encoder.inverse_transform([predicted_idx])[0])

    probabilities: dict[str, float] = {}
    confidence = 1.0

    if hasattr(pipeline.named_steps["classifier"], "predict_proba"):
        proba = pipeline.predict_proba(X)[0]
        for idx, cls in enumerate(label_encoder.classes_):
            probabilities[str(cls)] = float(proba[idx])
        confidence = float(np.max(proba))

    return {
        "predicted_label": predicted_label,
        "confidence": confidence,
        "probabilities": probabilities,
    }
