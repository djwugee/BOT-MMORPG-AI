import os
import time
import cv2
import numpy as np
import structlog
from bot_mmorpg.config import config
from bot_mmorpg.vision.screen import grab_screen
from bot_mmorpg.input.keyboard import key_check

logger = structlog.get_logger(__name__)


class Collector:
    """
    Handles data collection by capturing screen and input.
    """

    def __init__(self, session_name: str = "preprocessed"):
        self.config = config
        self.session_name = session_name
        self.data_dir = config.paths.data_dir
        os.makedirs(self.data_dir, exist_ok=True)
        self.starting_value = self._get_starting_value()

    def _get_starting_value(self) -> int:
        starting_value = 1
        while True:
            file_name = os.path.join(
                self.data_dir, f"{self.session_name}_training_data-{starting_value}.npy"
            )
            if os.path.exists(file_name):
                starting_value += 1
            else:
                break
        return starting_value

    def keys_to_output(self, keys):
        output = [0] * 9
        # W, S, A, D, WA, WD, SA, SD, NOKEY
        if "W" in keys and "A" in keys:
            output[4] = 1
        elif "W" in keys and "D" in keys:
            output[5] = 1
        elif "S" in keys and "A" in keys:
            output[6] = 1
        elif "S" in keys and "D" in keys:
            output[7] = 1
        elif "W" in keys:
            output[0] = 1
        elif "S" in keys:
            output[1] = 1
        elif "A" in keys:
            output[2] = 1
        elif "D" in keys:
            output[3] = 1
        else:
            output[8] = 1
        return output

    def collect(self):
        logger.info("Starting collection in 4 seconds...")
        for i in range(4, 0, -1):
            print(i)
            time.sleep(1)

        training_data = []
        paused = False
        logger.info("Collection STARTED")

        current_file_value = self.starting_value

        try:
            while True:
                if not paused:
                    # Capture
                    screen = grab_screen(region=self.config.game.region)
                    # Resize
                    screen = cv2.resize(screen, (self.config.game.width, self.config.game.height))

                    keys = key_check()
                    output = self.keys_to_output(keys)

                    # Original code also had gamepad, but I'll stick to keyboard for now
                    # as gamepad_check is not refactored yet.

                    training_data.append([screen, output])

                    if len(training_data) % 100 == 0:
                        logger.info("Collected samples", count=len(training_data))

                        if len(training_data) == 500:
                            file_name = os.path.join(
                                self.data_dir,
                                f"{self.session_name}_training_data-{current_file_value}.npy",
                            )
                            np.save(file_name, training_data)
                            logger.info("SAVED chunk", path=file_name)
                            training_data = []
                            current_file_value += 1

                keys = key_check()
                if "T" in keys:
                    paused = not paused
                    logger.info("Paused state changed", paused=paused)
                    time.sleep(1)

                if "Q" in keys:
                    logger.info("Quitting collection")
                    break
        except KeyboardInterrupt:
            logger.info("Collection interrupted by user")
        finally:
            if training_data:
                file_name = os.path.join(
                    self.data_dir, f"{self.session_name}_training_data-{current_file_value}.npy"
                )
                np.save(file_name, training_data)
                logger.info("Saved final partial chunk", path=file_name)
