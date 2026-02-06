import tflearn
import structlog
from bot_mmorpg.config import Config
from bot_mmorpg.models import architectures

logger = structlog.get_logger(__name__)


def get_model(model_name: str, config: Config) -> tflearn.DNN:
    """
    Model Factory to create and return the requested model architecture.
    """
    logger.info("Creating model", model_name=model_name)

    width = config.game.width
    height = config.game.height
    lr = config.model.learning_rate
    output = config.model.output_classes

    if model_name.lower() == "inception":
        return architectures.inception_v3(width, height, lr, output=output)
    elif model_name.lower() == "alexnet":
        return architectures.alexnet2(width, height, lr, output=output)
    else:
        logger.error("Unknown model architecture", model_name=model_name)
        raise ValueError(f"Unknown model architecture: {model_name}")
