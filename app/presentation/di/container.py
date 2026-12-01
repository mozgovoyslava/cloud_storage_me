from dishka import AsyncContainer, make_async_container

from presentation.config import Config, load_config
from presentation.di.dispatching import DispatchingProvider
from presentation.di.persistence import PersistenceProvider


def build_container(config: Config | None = None) -> AsyncContainer:
    if config is None:
        config = load_config()

    return make_async_container(
        PersistenceProvider(),
        DispatchingProvider(),
        context={Config: config},
    )
