import csv
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


REQUIRED_COLUMNS = {
    "post_id",
    "image_path",
    "caption",
    "hashtags",
    "posted_at",
    "source",
}
HASHTAG_SEPARATOR = re.compile(r"[\s,]+")


@dataclass(frozen=True)
class FashionPost:
    post_id: str
    image_path: Path
    caption: str
    hashtags: tuple[str, ...]
    posted_at: datetime
    source: str

    @property
    def text(self) -> str:
        return " ".join((self.caption, *self.hashtags)).strip()


def load_post_manifest(manifest_path: Path) -> list[FashionPost]:
    """Load and validate social-post records from a CSV manifest."""
    manifest_path = manifest_path.expanduser().resolve()
    with manifest_path.open(encoding="utf-8-sig", newline="") as manifest_file:
        reader = csv.DictReader(manifest_file)
        columns = set(reader.fieldnames or ())
        missing_columns = REQUIRED_COLUMNS - columns
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"Post manifest is missing required columns: {missing}")

        posts: list[FashionPost] = []
        for row_number, row in enumerate(reader, start=2):
            post_id = (row["post_id"] or "").strip()
            image_value = (row["image_path"] or "").strip()
            caption = (row["caption"] or "").strip()
            posted_at_value = (row["posted_at"] or "").strip()
            source = (row["source"] or "").strip()
            if not all((post_id, image_value, caption, posted_at_value, source)):
                raise ValueError(
                    f"Post manifest row {row_number} has an empty required value."
                )

            image_path = Path(image_value).expanduser()
            if not image_path.is_absolute():
                image_path = manifest_path.parent / image_path
            image_path = image_path.resolve()
            if not image_path.is_file():
                raise FileNotFoundError(
                    f"Post manifest row {row_number} references a missing image: "
                    f"{image_path}"
                )

            try:
                posted_at = datetime.fromisoformat(
                    posted_at_value.replace("Z", "+00:00")
                )
            except ValueError as error:
                raise ValueError(
                    f"Post manifest row {row_number} has an invalid ISO 8601 "
                    f"timestamp: {posted_at_value}"
                ) from error

            hashtags_value = row["hashtags"] or ""
            hashtags = tuple(
                f"#{tag.lstrip('#')}"
                for tag in HASHTAG_SEPARATOR.split(hashtags_value.strip())
                if tag.strip("#")
            )
            posts.append(
                FashionPost(
                    post_id=post_id,
                    image_path=image_path,
                    caption=caption,
                    hashtags=hashtags,
                    posted_at=posted_at,
                    source=source,
                )
            )

    return posts
