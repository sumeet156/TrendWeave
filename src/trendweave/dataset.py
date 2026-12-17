from pathlib import Path

from trendweave.settings import RAW_DATA_DIR


IMAGE_EXTENSIONS = {".bmp", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"}


def image_inventory(
    data_dir: Path = RAW_DATA_DIR, preview_limit: int = 8
) -> tuple[int, list[Path]]:
    """Return the image count and a deterministic sample for dashboard previews."""
    if preview_limit < 0:
        raise ValueError("preview_limit must be zero or greater.")
    if not data_dir.is_dir():
        return 0, []

    image_paths = sorted(
        path
        for path in data_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )
    return len(image_paths), image_paths[:preview_limit]


def count_images(data_dir: Path = RAW_DATA_DIR) -> int:
    """Count supported image files in a dataset directory and its subdirectories."""
    if not data_dir.is_dir():
        return 0

    return sum(
        1
        for path in data_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )


def find_styles_csv(data_dir: Path = RAW_DATA_DIR) -> Path | None:
    """Find the product metadata CSV in a Kaggle Fashion Product Images folder."""
    if not data_dir.is_dir():
        return None

    return next(
        (
            path
            for path in sorted(data_dir.rglob("*.csv"))
            if path.name.casefold() == "styles.csv"
        ),
        None,
    )
