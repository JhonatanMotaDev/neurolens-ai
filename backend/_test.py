import sys, traceback
sys.path.insert(0, '.')

try:
    from ml.feature_extraction.extractor import extract_features
    from ml.config import FeatureConfig
    result = extract_features('storage/eeg/15227299e5714b89b9316be7002b4d41.edf', FeatureConfig())
    print('OK shape:', result.shape)
except Exception:
    traceback.print_exc()
