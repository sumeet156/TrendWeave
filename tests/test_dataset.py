from pathlib import Path

import pytest

from trendweave.dataset import count_images, find_styles_csv, image_inventory


def test_count_images_in_nested_directories(tmp_path: Path) -> None:
    nested_dir = tmp_path / "nested"
    nested_dir.mkdir()
    (tmp_path / "shirt.JPG").touch()
    (nested_dir / "shoe.webp").touch()
    (nested_dir / "captions.csv").touch()

    assert count_images(tmp_path) == 2


def test_count_images_returns_zero_for_missing_directory(tmp_path: Path) -> None:
    assert count_images(tmp_path / "missing") == 0


def test_image_inventory_returns_sorted_preview(tmp_path: Path) -> None:
    (tmp_path / "z-shirt.jpg").touch()
    (tmp_path / "a-shoe.png").touch()
    (tmp_path / "notes.txt").touch()

    image_count, preview = image_inventory(tmp_path, preview_limit=1)

    assert image_count == 2
    assert preview == [tmp_path / "a-shoe.png"]


def test_image_inventory_rejects_negative_preview_limit(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="preview_limit must be zero or greater"):
        image_inventory(tmp_path, preview_limit=-1)


def test_find_styles_csv_is_case_insensitive(tmp_path: Path) -> None:
    nested_dir = tmp_path / "catalog"
    nested_dir.mkdir()
    styles_path = nested_dir / "Styles.CSV"
    styles_path.touch()

    assert find_styles_csv(tmp_path) == styles_path
