from dishka import AsyncContainer, make_async_container

from presentation.config import Config, load_config
from presentation.di.dispatching import DispatchingProvider, StorageCredentialsCipherProvider
from presentation.di.persistence import PersistenceProvider
from presentation.di.storage_providers import StorageProvidersProvider


def build_container(config: Config | None = None) -> AsyncContainer:
    if config is None:
        config = load_config()

    return make_async_container(
        PersistenceProvider(),
        DispatchingProvider(),
        StorageCredentialsCipherProvider(),
        StorageProvidersProvider(),
        context={Config: config},
    )
