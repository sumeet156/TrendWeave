from pathlib import Path

from trendweave.settings import RAW_DATA_DIR


IMAGE_EXTENSIONS = {".bmp", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"}


def count_images(data_dir: Path = RAW_DATA_DIR) -> int:
    """Count supported image files in a dataset directory and its subdirectories."""
    if not data_dir.is_dir():
        return 0

    return sum(
        1
        for path in data_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )
