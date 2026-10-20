from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "data" / "candidate-rules.json"
VOCAB_PATH = ROOT / "data" / "attribute-vocabulary.json"
SOURCES_PATH = ROOT / "data" / "sources.json"
SAMPLE_WARDROBE_PATH = ROOT / "data" / "sample-wardrobe.json"
THRESHOLDS_PATH = ROOT / "config" / "observation-thresholds.json"
MODEL_PATH = ROOT / "models" / "pose_landmarker_lite.task"
STATIC_DIR = ROOT / "static"
