from pathlib import Path


DATASET_HANDLE = "paramaggarwal/fashion-product-images-small"


def download_dataset() -> Path:
    """Download the Kaggle dataset with KaggleHub and return its cache directory."""
    try:
        import kagglehub
    except ImportError as error:
        raise RuntimeError(
            "KaggleHub is optional; install it with "
            '`python -m pip install -e ".[data]"`.'
        ) from error

    dataset_path = Path(kagglehub.dataset_download(DATASET_HANDLE)).expanduser()
    if not dataset_path.is_dir():
        raise FileNotFoundError(
            f"KaggleHub returned a dataset path that does not exist: {dataset_path}"
        )

    return dataset_path.resolve()


def main() -> None:
    print(download_dataset())


if __name__ == "__main__":
    main()
