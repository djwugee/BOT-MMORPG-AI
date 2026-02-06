from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class GameSettings(BaseSettings):
    window_title: str = Field(default="Genshin Impact", description="The title of the game window")
    width: int = Field(default=480, description="Width of the screen capture")
    height: int = Field(default=270, description="Height of the screen capture")
    region: Optional[tuple[int, int, int, int]] = Field(
        default=None, description="Specific region to grab (left, top, x2, y2)"
    )


class ModelSettings(BaseSettings):
    name: str = Field(default="inception", description="Model architecture name")
    learning_rate: float = Field(default=1e-3, description="Learning rate for training")
    epochs: int = Field(default=30, description="Number of training epochs")
    checkpoint_dir: str = Field(default="model", description="Directory for model checkpoints")
    model_name: str = Field(default="test", description="Model filename")
    load_model: bool = Field(default=False, description="Whether to load a previous model")
    prev_model: str = Field(default="", description="Path to the previous model to load")
    output_classes: int = Field(default=9, description="Number of output classes")


class PathsSettings(BaseSettings):
    data_dir: str = Field(default="data", description="Directory where training data is stored")
    log_dir: str = Field(default="logs", description="Directory for logs")


class Config(BaseSettings):
    game: GameSettings = GameSettings()
    model: ModelSettings = ModelSettings()
    paths: PathsSettings = PathsSettings()

    model_config = SettingsConfigDict(env_file=".env", env_nested_delimiter="__", env_prefix="BOT_")


config = Config()
