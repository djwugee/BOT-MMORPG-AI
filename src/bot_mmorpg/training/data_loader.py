import os
import numpy as np
import structlog
from typing import Tuple, List, Generator
from bot_mmorpg.config import config

logger = structlog.get_logger(__name__)


class DataLoader:
    """
    Handles loading and preprocessing of training data from .npy files.
    """

    def __init__(self, data_dir: str, width: int, height: int, test_size: int = 50):
        self.data_dir = data_dir
        self.width = width
        self.height = height
        self.test_size = test_size
        self.logger = logger.bind(data_dir=data_dir)

    def get_data_files(self) -> List[str]:
        """Returns a list of all preprocessed training data files."""
        files = [
            f
            for f in os.listdir(self.data_dir)
            if f.startswith("preprocessed_training_data-") and f.endswith(".npy")
        ]
        # Sort files by index
        try:
            files.sort(key=lambda x: int(x.split("-")[1].split(".")[0]))
        except (IndexError, ValueError):
            files.sort()
        return files

    def load_file(self, file_path: str) -> Tuple[np.ndarray, List, np.ndarray, List]:
        """Loads a single .npy file and splits it into train and test sets."""
        if not os.path.exists(file_path):
            self.logger.error("File not found", file_path=file_path)
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            train_data = np.load(file_path, allow_pickle=True)

            if len(train_data) <= self.test_size:
                self.logger.warning(
                    "Data file too small for requested test size",
                    file_path=file_path,
                    size=len(train_data),
                )
                train = train_data
                test = train_data  # fallback
            else:
                train = train_data[: -self.test_size]
                test = train_data[-self.test_size :]

            x_train = np.array([i[0] for i in train]).reshape(-1, self.width, self.height, 3)
            y_train = [i[1] for i in train]

            x_test = np.array([i[0] for i in test]).reshape(-1, self.width, self.height, 3)
            y_test = [i[1] for i in test]

            return x_train, y_train, x_test, y_test
        except Exception:
            self.logger.exception("Failed to load or process data file", file_path=file_path)
            raise

    def data_generator(
        self, shuffle: bool = True
    ) -> Generator[Tuple[np.ndarray, List, np.ndarray, List], None, None]:
        """Generator that yields train/test pairs from files."""
        files = self.get_data_files()
        if not files:
            self.logger.error("No data files found in directory")
            return

        file_indices = list(range(len(files)))
        if shuffle:
            np.random.shuffle(file_indices)

        for idx in file_indices:
            file_path = os.path.join(self.data_dir, files[idx])
            try:
                yield self.load_file(file_path)
            except Exception:
                continue
