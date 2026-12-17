import csv
from datetime import datetime, timezone
from pathlib import Path

import pytest

from trendweave.post_manifest import FashionPost, load_post_manifest


def _write_manifest(
    directory: Path, image_path: str, posted_at: str = "2026-06-01T12:30:00Z"
) -> Path:
    manifest_path = directory / "posts.csv"
    with manifest_path.open("w", encoding="utf-8", newline="") as manifest_file:
        writer = csv.DictWriter(
            manifest_file,
            fieldnames=(
                "post_id",
                "image_path",
                "caption",
                "hashtags",
                "posted_at",
                "source",
            ),
        )
        writer.writeheader()
        writer.writerow(
            {
                "post_id": "post-1",
                "image_path": image_path,
                "caption": "Relaxed summer linen",
                "hashtags": "#linen #summerstyle",
                "posted_at": posted_at,
                "source": "licensed-test-data",
            }
        )
    return manifest_path


def test_load_post_manifest_resolves_image_and_normalizes_hashtags(
    tmp_path: Path,
) -> None:
    image_path = tmp_path / "look.jpg"
    image_path.touch()
    manifest_path = _write_manifest(tmp_path, image_path.name)

    posts = load_post_manifest(manifest_path)

    assert posts == [
        FashionPost(
            post_id="post-1",
            image_path=image_path.resolve(),
            caption="Relaxed summer linen",
            hashtags=("#linen", "#summerstyle"),
            posted_at=datetime(2026, 6, 1, 12, 30, tzinfo=timezone.utc),
            source="licensed-test-data",
        )
    ]
    assert posts[0].text == "Relaxed summer linen #linen #summerstyle"


def test_load_post_manifest_rejects_missing_image(tmp_path: Path) -> None:
    manifest_path = _write_manifest(tmp_path, "missing.jpg")

    with pytest.raises(FileNotFoundError, match="missing image"):
        load_post_manifest(manifest_path)


def test_load_post_manifest_rejects_invalid_timestamp(tmp_path: Path) -> None:
    image_path = tmp_path / "look.jpg"
    image_path.touch()
    manifest_path = _write_manifest(tmp_path, image_path.name, "not-a-date")

    with pytest.raises(ValueError, match="invalid ISO 8601 timestamp"):
        load_post_manifest(manifest_path)
