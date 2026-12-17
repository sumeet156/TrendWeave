import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from trendweave.download_dataset import DATASET_HANDLE, download_dataset


def test_download_dataset_returns_kagglehub_cache_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[str] = []

    def fake_dataset_download(handle: str) -> str:
        calls.append(handle)
        return str(tmp_path)

    monkeypatch.setitem(
        sys.modules,
        "kagglehub",
        SimpleNamespace(dataset_download=fake_dataset_download),
    )

    assert download_dataset() == tmp_path.resolve()
    assert calls == [DATASET_HANDLE]


def test_download_dataset_rejects_nonexistent_cache_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    missing_path = tmp_path / "missing"
    monkeypatch.setitem(
        sys.modules,
        "kagglehub",
        SimpleNamespace(dataset_download=lambda _: str(missing_path)),
    )

    with pytest.raises(FileNotFoundError, match="does not exist"):
        download_dataset()
