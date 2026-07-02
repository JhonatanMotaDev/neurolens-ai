from dataclasses import dataclass, field
from typing import Any


@dataclass
class FeatureConfig:
    """Feature extraction parameters — versioned with saved models."""

    band_powers: bool = True
    bands: dict[str, tuple[float, float]] = field(
        default_factory=lambda: {
            "delta": (0.5, 4.0),
            "theta": (4.0, 8.0),
            "alpha": (8.0, 13.0),
            "beta": (13.0, 30.0),
            "gamma": (30.0, 45.0),
        }
    )
    use_channel_mean: bool = True
    max_channels_for_features: int = 32

    def to_dict(self) -> dict[str, Any]:
        return {
            "band_powers": self.band_powers,
            "bands": {k: list(v) for k, v in self.bands.items()},
            "use_channel_mean": self.use_channel_mean,
            "max_channels_for_features": self.max_channels_for_features,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FeatureConfig":
        bands = {k: tuple(v) for k, v in data.get("bands", {}).items()}
        return cls(
            band_powers=data.get("band_powers", True),
            bands=bands or cls().bands,
            use_channel_mean=data.get("use_channel_mean", True),
            max_channels_for_features=data.get("max_channels_for_features", 32),
        )


@dataclass
class PreprocessingConfig:
    """Signal preprocessing parameters serialized with each model bundle."""

    l_freq: float = 0.5
    h_freq: float = 45.0
    notch_freq: float | None = 50.0
    resample_hz: float | None = None
    reference: str = "average"

    def to_dict(self) -> dict[str, Any]:
        return {
            "l_freq": self.l_freq,
            "h_freq": self.h_freq,
            "notch_freq": self.notch_freq,
            "resample_hz": self.resample_hz,
            "reference": self.reference,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "PreprocessingConfig":
        data = data or {}
        return cls(
            l_freq=data.get("l_freq", 0.5),
            h_freq=data.get("h_freq", 45.0),
            notch_freq=data.get("notch_freq", 50.0),
            resample_hz=data.get("resample_hz"),
            reference=data.get("reference", "average"),
        )
