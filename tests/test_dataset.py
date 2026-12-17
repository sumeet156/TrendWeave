from pathlib import Path

from trendweave.dataset import count_images


def test_count_images_in_nested_directories(tmp_path: Path) -> None:
    nested_dir = tmp_path / "nested"
    nested_dir.mkdir()
    (tmp_path / "shirt.JPG").touch()
    (nested_dir / "shoe.webp").touch()
    (nested_dir / "captions.csv").touch()

    assert count_images(tmp_path) == 2


def test_count_images_returns_zero_for_missing_directory(tmp_path: Path) -> None:
    assert count_images(tmp_path / "missing") == 0
