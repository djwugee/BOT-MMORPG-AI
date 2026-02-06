import typer
import structlog
from typing import Optional
from bot_mmorpg.config import config
from bot_mmorpg.training.trainer import Trainer
from bot_mmorpg.core.collector import Collector
from bot_mmorpg.core.runner import Runner

app = typer.Typer(help="AI-powered bot for MMORPG and RPG games.")
logger = structlog.get_logger(__name__)


@app.command()
def train(
    epochs: Optional[int] = typer.Option(None, help="Number of training epochs"),
    model: Optional[str] = typer.Option(None, help="Model architecture name"),
    lr: Optional[float] = typer.Option(None, help="Learning rate"),
):
    """
    Train the AI model with collected data.
    """
    if epochs:
        config.model.epochs = epochs
    if model:
        config.model.name = model
    if lr:
        config.model.learning_rate = lr

    logger.info("Starting training command")
    trainer = Trainer()
    trainer.train()


@app.command()
def collect(
    session_name: str = typer.Option("preprocessed", help="Name of the collection session")
):
    """
    Collect training data by capturing screen and keys.
    """
    logger.info("Starting data collection")
    collector = Collector(session_name=session_name)
    collector.collect()


@app.command()
def run(mode: str = typer.Option("inference", help="Run mode (inference/test)")):
    """
    Run the bot in the game.
    """
    logger.info("Starting bot run", mode=mode)
    runner = Runner()
    runner.run()


if __name__ == "__main__":
    app()
