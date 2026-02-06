import os
import structlog
from bot_mmorpg.config import config
from bot_mmorpg.models.factory import get_model
from bot_mmorpg.training.data_loader import DataLoader

logger = structlog.get_logger(__name__)


class Trainer:
    """
    Orchestrates the training process.
    """

    def __init__(self):
        self.config = config
        self.model = get_model(config.model.name, config)
        self.loader = DataLoader(
            data_dir=config.paths.data_dir, width=config.game.width, height=config.game.height
        )

        if config.model.load_model and config.model.prev_model:
            if os.path.exists(config.model.prev_model):
                self.model.load(config.model.prev_model)
                logger.info("Loaded previous model", path=config.model.prev_model)
            else:
                logger.warning("Previous model file not found", path=config.model.prev_model)

    def train(self):
        """Executes the training loop."""
        logger.info("Starting training", epochs=self.config.model.epochs)

        for epoch in range(self.config.model.epochs):
            logger.info("Starting epoch", epoch=epoch + 1)

            count = 0
            for x_train, y_train, x_test, y_test in self.loader.data_generator(shuffle=True):
                try:
                    self.model.fit(
                        {"input": x_train},
                        {"targets": y_train},
                        n_epoch=1,
                        validation_set=({"input": x_test}, {"targets": y_test}),
                        snapshot_step=2500,
                        show_metric=True,
                        run_id=self.config.model.model_name,
                    )

                    count += 1
                    if count % 10 == 0:
                        self.save_model()
                except Exception:
                    logger.exception("Training step failed")

            self.save_model()
            logger.info("Finished epoch", epoch=epoch + 1)

    def save_model(self):
        """Saves the model checkpoint."""
        save_path = os.path.join(self.config.model.checkpoint_dir, self.config.model.model_name)
        os.makedirs(self.config.model.checkpoint_dir, exist_ok=True)
        self.model.save(save_path)
        logger.info("Model saved", path=save_path)


if __name__ == "__main__":
    trainer = Trainer()
    trainer.train()
