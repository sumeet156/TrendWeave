import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
data_dir = os.environ.get("TRENDWEAVE_DATA_DIR")
RAW_DATA_DIR = (
    Path(data_dir).expanduser()
    if data_dir
    else PROJECT_ROOT / "data" / "raw"
)
