"""Adapter factory for creating data source adapters."""

from typing import Dict, Type

from backend.adapters.base import DataSourceAdapter
from backend.config.data_sources import DATA_SOURCES
from backend.utils.logger import logger


class AdapterFactory:
    """Factory for creating and managing data source adapters."""

    _registry: Dict[str, Type[DataSourceAdapter]] = {}

    @classmethod
    def register(cls, source_type: str, adapter_class: Type[DataSourceAdapter]) -> None:
        """Register an adapter class for a data source type.

        Args:
            source_type: Data source type identifier (e.g. "listing").
            adapter_class: Adapter class to register.
        """
        cls._registry[source_type] = adapter_class
        logger.info(f"Registered adapter: {source_type} -> {adapter_class.__name__}")

    @classmethod
    def create(cls, source_type: str) -> DataSourceAdapter:
        """Create an adapter instance for the given source type.

        Args:
            source_type: Data source type identifier.

        Returns:
            Configured adapter instance.

        Raises:
            ValueError: If no adapter is registered for the source type.
        """
        if source_type not in cls._registry:
            available = list(cls._registry.keys())
            raise ValueError(
                f"未注册的数据源类型: {source_type}，可用类型: {available}"
            )

        config = DATA_SOURCES.get(source_type)
        if not config:
            raise ValueError(f"未找到数据源配置: {source_type}")

        adapter_class = cls._registry[source_type]
        return adapter_class(config)
