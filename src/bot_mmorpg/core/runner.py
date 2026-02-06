import time
import random
import cv2
import numpy as np
import structlog
from collections import deque
from bot_mmorpg.config import config
from bot_mmorpg.models.factory import get_model
from bot_mmorpg.vision.screen import grab_screen
from bot_mmorpg.input.keyboard import (
    press_key,
    release_key,
    key_check,
    KEY_W,
    KEY_A,
    KEY_S,
    KEY_D,
)
from bot_mmorpg.input.gamepad import (
    gamepad_lt,
    gamepad_rt,
    game_lx_left,
    game_lx_right,
    game_ly_up,
    game_ly_down,
    look_rx_left,
    look_rx_right,
    look_ry_up,
    look_ry_down,
    button_a,
    button_b,
    button_x,
    button_y,
)

logger = structlog.get_logger(__name__)


class Runner:
    """
    Handles the execution of the bot in the game.
    """

    def __init__(self):
        self.config = config
        self.model = get_model(config.model.name, config)
        if config.model.load_model and config.model.prev_model:
            self.model.load(config.model.prev_model)
            logger.info("Loaded model for inference", path=config.model.prev_model)

        self.motion_log = deque(maxlen=25)
        self.motion_req = 800

    def straight(self):
        press_key(KEY_W)
        release_key(KEY_A)
        release_key(KEY_D)
        release_key(KEY_S)

    def left(self):
        if random.randrange(0, 3) == 1:
            press_key(KEY_W)
        else:
            release_key(KEY_W)
        press_key(KEY_A)
        release_key(KEY_S)
        release_key(KEY_D)

    def right(self):
        if random.randrange(0, 3) == 1:
            press_key(KEY_W)
        else:
            release_key(KEY_W)
        press_key(KEY_D)
        release_key(KEY_A)
        release_key(KEY_S)

    def reverse(self):
        press_key(KEY_S)
        release_key(KEY_A)
        release_key(KEY_W)
        release_key(KEY_D)

    def forward_left(self):
        press_key(KEY_W)
        press_key(KEY_A)
        release_key(KEY_D)
        release_key(KEY_S)

    def forward_right(self):
        press_key(KEY_W)
        press_key(KEY_D)
        release_key(KEY_A)
        release_key(KEY_S)

    def reverse_left(self):
        press_key(KEY_S)
        press_key(KEY_A)
        release_key(KEY_W)
        release_key(KEY_D)

    def reverse_right(self):
        press_key(KEY_S)
        press_key(KEY_D)
        release_key(KEY_W)
        release_key(KEY_A)

    def no_keys(self):
        if random.randrange(0, 3) == 1:
            press_key(KEY_W)
        else:
            release_key(KEY_W)
        release_key(KEY_A)
        release_key(KEY_S)
        release_key(KEY_D)

    def run(self):
        logger.info("Starting runner in 4 seconds...")
        for i in range(4, 0, -1):
            print(i)
            time.sleep(1)

        paused = False
        logger.info("Runner STARTED")

        try:
            while True:
                if not paused:
                    last_time = time.time()
                    # Capture and preprocess
                    screen = grab_screen(region=self.config.game.region)
                    screen = cv2.resize(screen, (self.config.game.width, self.config.game.height))

                    # Prediction
                    # Consistent with training data loader scrambling for legacy compatibility
                    prediction = self.model.predict(
                        [screen.reshape(self.config.game.width, self.config.game.height, 3)]
                    )[0]
                    mode_choice = np.argmax(prediction)
                    val_prediction = prediction[mode_choice]

                    # Execute action
                    self.execute_action(mode_choice, val_prediction)

                    logger.debug(
                        "Loop took", seconds=round(time.time() - last_time, 3), choice=mode_choice
                    )

                keys = key_check()
                if "T" in keys:
                    paused = not paused
                    logger.info("Paused state changed", paused=paused)
                    if paused:
                        self.release_all()
                    time.sleep(1)

                if "Q" in keys:
                    logger.info("Quitting runner")
                    break
        except KeyboardInterrupt:
            logger.info("Runner interrupted")
        finally:
            self.release_all()

    def execute_action(self, mode_choice, val_prediction):
        # KEYBOARD INPUT
        if mode_choice == 0:
            self.straight()
        elif mode_choice == 1:
            self.reverse()
        elif mode_choice == 2:
            self.left()
        elif mode_choice == 3:
            self.right()
        elif mode_choice == 4:
            self.forward_left()
        elif mode_choice == 5:
            self.forward_right()
        elif mode_choice == 6:
            self.reverse_left()
        elif mode_choice == 7:
            self.reverse_right()
        elif mode_choice == 8:
            self.no_keys()
        # GAMEPAD INPUT
        elif mode_choice == 9:
            gamepad_lt()
        elif mode_choice == 10:
            gamepad_rt()
        elif mode_choice == 11:
            if val_prediction < 0:
                game_lx_left()
            else:
                game_lx_right()
        elif mode_choice == 12:
            if val_prediction < 0:
                game_ly_down()
            else:
                game_ly_up()
        elif mode_choice == 13:
            if val_prediction < 0:
                look_rx_left()
            else:
                look_rx_right()
        elif mode_choice == 14:
            if val_prediction < 0:
                look_ry_down()
            else:
                look_ry_up()
        elif mode_choice == 25:
            button_a()
        elif mode_choice == 26:
            button_b()
        elif mode_choice == 27:
            button_x()
        elif mode_choice == 28:
            button_y()
        else:
            self.release_all()

    def release_all(self):
        release_key(KEY_W)
        release_key(KEY_A)
        release_key(KEY_S)
        release_key(KEY_D)
