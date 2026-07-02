from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.svm import SVC

from ml.config import FeatureConfig, PreprocessingConfig


def _build_classifier(classifier_type: str, hyperparameters: dict[str, Any] | None):
    hp = hyperparameters or {}
    if classifier_type == "random_forest":
        return RandomForestClassifier(
            n_estimators=hp.get("n_estimators", 100),
            max_depth=hp.get("max_depth", None),
            random_state=hp.get("random_state", 42),
            class_weight="balanced",
        )
    if classifier_type == "svm":
        return SVC(
            kernel=hp.get("kernel", "rbf"),
            C=hp.get("C", 1.0),
            probability=True,
            random_state=hp.get("random_state", 42),
        )
    if classifier_type == "logistic":
        return LogisticRegression(
            max_iter=hp.get("max_iter", 1000),
            random_state=hp.get("random_state", 42),
            class_weight="balanced",
        )
    raise ValueError(f"Unknown classifier: {classifier_type}")


def train_classifier(
    X: np.ndarray,
    y: list[str],
    *,
    classifier_type: str = "random_forest",
    hyperparameters: dict[str, Any] | None = None,
    test_size: float = 0.2,
    random_state: int = 42,
    min_samples_per_class: int = 1,
    subject_ids: list[str | None] | None = None,
    preprocessing_config: PreprocessingConfig | None = None,
) -> tuple[Pipeline, dict[str, Any], LabelEncoder, FeatureConfig, PreprocessingConfig]:
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)
    class_counts = np.bincount(y_encoded)
    if np.any(class_counts < min_samples_per_class):
        raise ValueError(
            f"Each class must have at least {min_samples_per_class} samples for training"
        )

    preprocessing_config = preprocessing_config or PreprocessingConfig()
    groups = None
    use_group_split = (
        subject_ids is not None
        and len(subject_ids) == len(y)
        and all(subject_id for subject_id in subject_ids)
        and len(set(subject_ids)) > 1
    )
    if use_group_split:
        groups = np.asarray(subject_ids, dtype=object)

    clf = _build_classifier(classifier_type, hyperparameters)
    pipeline = Pipeline([("scaler", StandardScaler()), ("classifier", clf)])

    split_strategy = "full_dataset"
    if use_group_split:
        splitter = StratifiedGroupKFold(n_splits=2, shuffle=True, random_state=random_state)
        train_idx, test_idx = next(splitter.split(X, y_encoded, groups))
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y_encoded[train_idx], y_encoded[test_idx]
        split_strategy = "stratified_group_holdout"
    elif len(X) >= 4 and len(np.unique(y_encoded)) >= 2:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=test_size, random_state=random_state, stratify=y_encoded
        )
        split_strategy = "stratified_holdout"
    else:
        X_train, y_train = X, y_encoded
        X_test = np.empty((0, X.shape[1]), dtype=X.dtype)
        y_test = np.empty((0,), dtype=y_encoded.dtype)

    if len(y_test) > 0:
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        metrics: dict[str, Any] = {
            "accuracy": float(accuracy_score(y_test, y_pred)),
            "f1_macro": float(f1_score(y_test, y_pred, average="macro")),
            "classification_report": classification_report(
                y_test, y_pred, labels=list(range(len(label_encoder.classes_))), target_names=label_encoder.classes_, output_dict=True, zero_division=0
            ),
            "n_train": int(len(y_train)),
            "n_test": int(len(y_test)),
            "n_features": int(X.shape[1]),
            "classes": label_encoder.classes_.tolist(),
            "split_strategy": split_strategy,
            "subject_ids_used": bool(use_group_split),
        }
    else:
        pipeline.fit(X, y_encoded)
        y_pred = pipeline.predict(X)
        metrics = {
            "accuracy": float(accuracy_score(y_encoded, y_pred)),
            "f1_macro": float(f1_score(y_encoded, y_pred, average="macro")),
            "n_train": int(len(y_encoded)),
            "n_test": 0,
            "n_features": int(X.shape[1]),
            "classes": label_encoder.classes_.tolist(),
            "note": "trained on full dataset (too few samples to split)",
            "split_strategy": split_strategy,
            "subject_ids_used": bool(use_group_split),
        }

    unique_groups = np.unique(groups) if groups is not None else None
    if len(np.unique(y_encoded)) >= 2 and len(X) >= 5:
        if groups is not None and unique_groups is not None and len(unique_groups) >= 2:
            n_splits = min(3, len(unique_groups))
            if n_splits >= 2:
                try:
                    cv = StratifiedGroupKFold(
                        n_splits=n_splits, shuffle=True, random_state=random_state
                    )
                    cv_scores = cross_val_score(
                        pipeline,
                        X,
                        y_encoded,
                        groups=groups,
                        cv=cv,
                        scoring="f1_macro",
                    )
                    metrics["cv_f1_macro_mean"] = float(np.mean(cv_scores))
                    metrics["cv_strategy"] = f"stratified_group_{n_splits}fold"
                except ValueError as exc:
                    metrics["cv_warning"] = f"Grouped CV skipped: {exc}"
        else:
            try:
                cv_scores = cross_val_score(
                    pipeline, X, y_encoded, cv=min(3, len(X)), scoring="f1_macro"
                )
                metrics["cv_f1_macro_mean"] = float(np.mean(cv_scores))
                metrics["cv_strategy"] = f"stratified_{min(3, len(X))}fold"
            except ValueError as exc:
                metrics["cv_warning"] = f"CV skipped: {exc}"

    feature_config = FeatureConfig()
    return pipeline, metrics, label_encoder, feature_config, preprocessing_config


def save_model_bundle(
    path: Path,
    pipeline: Pipeline,
    label_encoder: LabelEncoder,
    feature_config: FeatureConfig,
    preprocessing_config: PreprocessingConfig,
    metadata: dict[str, Any],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    bundle = {
        "pipeline": pipeline,
        "label_encoder": label_encoder,
        "feature_config": feature_config.to_dict(),
        "preprocessing_config": preprocessing_config.to_dict(),
        "metadata": metadata,
    }
    joblib.dump(bundle, path)


def load_model_bundle(path: Path) -> dict[str, Any]:
    return joblib.load(path)
