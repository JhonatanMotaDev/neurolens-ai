from pathlib import Path

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler

from ml.config import FeatureConfig, PreprocessingConfig
from ml.inference.predictor import predict_from_file
from ml.training.trainer import save_model_bundle, train_classifier


def test_train_classifier_uses_subject_groups_when_available() -> None:
    X = np.array(
        [
            [0.1, 0.2],
            [0.2, 0.1],
            [1.0, 1.1],
            [1.1, 1.0],
        ],
        dtype=float,
    )
    y = ["control", "disease", "control", "disease"]
    subject_ids = ["subject-1", "subject-1", "subject-2", "subject-2"]

    pipeline, metrics, label_encoder, feature_config, preprocessing_config = train_classifier(
        X,
        y,
        classifier_type="logistic",
        subject_ids=subject_ids,
        random_state=7,
    )

    assert metrics["split_strategy"] == "stratified_group_holdout"
    assert metrics["subject_ids_used"] is True
    assert label_encoder.classes_.tolist() == ["control", "disease"]
    assert isinstance(feature_config, FeatureConfig)
    assert isinstance(preprocessing_config, PreprocessingConfig)
    assert pipeline.named_steps["classifier"].__class__.__name__ == "LogisticRegression"


def test_train_classifier_enforces_min_samples_per_class() -> None:
    X = np.array(
        [
            [0.0, 0.0],
            [1.0, 1.0],
            [0.0, 1.0],
        ],
        dtype=float,
    )
    y = ["control", "control", "disease"]

    with pytest.raises(ValueError, match="at least 2 samples"):
        train_classifier(
            X,
            y,
            classifier_type="logistic",
            min_samples_per_class=2,
        )


def test_predict_from_file_uses_serialized_preprocessing_config(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    X = np.array(
        [
            [0.0, 0.0],
            [1.0, 1.0],
            [0.0, 1.0],
            [1.0, 0.0],
        ],
        dtype=float,
    )
    y = np.array([0, 1, 0, 1], dtype=int)

    pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "classifier",
                LogisticRegression(max_iter=1000, random_state=42),
            ),
        ]
    )
    pipeline.fit(X, y)

    label_encoder = LabelEncoder()
    label_encoder.fit(["control", "disease"])

    feature_config = FeatureConfig(max_channels_for_features=4)
    preprocessing_config = PreprocessingConfig(
        l_freq=1.0,
        h_freq=30.0,
        notch_freq=None,
        resample_hz=128.0,
        reference="average",
    )

    model_path = tmp_path / "model.joblib"
    save_model_bundle(
        model_path,
        pipeline,
        label_encoder,
        feature_config,
        preprocessing_config,
        metadata={"test": True},
    )

    captured: dict[str, object] = {}

    def fake_extract_features(
        file_path: str,
        config: FeatureConfig | None = None,
        preprocessing_config: PreprocessingConfig | None = None,
    ) -> np.ndarray:
        captured["file_path"] = file_path
        captured["config"] = config
        captured["preprocessing_config"] = preprocessing_config
        return np.array([0.0, 0.0], dtype=float)

    monkeypatch.setattr("ml.inference.predictor.extract_features", fake_extract_features)

    result = predict_from_file(model_path, "dummy.edf")

    assert captured["file_path"] == "dummy.edf"
    assert captured["config"] == feature_config
    assert captured["preprocessing_config"] == preprocessing_config
    assert result["predicted_label"] in {"control", "disease"}
