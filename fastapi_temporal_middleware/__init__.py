import os
from dataclasses import dataclass, field
import socket
from typing import Mapping, Optional, Union, Sequence

import temporalio
from temporalio.runtime import Runtime
from temporalio.client import Plugin, Interceptor
from temporalio.service import RetryConfig, KeepAliveConfig, HttpConnectProxyConfig, TLSConfig
from .converter import PydanticPayloadConverter, DataConverter
from temporalio.client import Client



@dataclass
class TemporalClientConfig:
    """Config for connecting to the server."""

    target_host: str = "localhost:7233"
    namespace: str = "default"
    api_key: Optional[str] = None
    use_paydantic_dataconverter: bool = False
    data_converter: DataConverter = DataConverter.default,
    plugins: Sequence[Plugin] = field(default_factory=list)
    interceptors: Sequence[Interceptor] = field(default_factory=list)
    default_workflow_query_reject_condition: Optional[
        temporalio.common.QueryRejectCondition
    ] = None
    tls: Union[bool, TLSConfig] = False
    retry_config: Optional[RetryConfig] = None
    keep_alive_config: Optional[KeepAliveConfig] = KeepAliveConfig.default
    rpc_metadata: Mapping[str, Union[str, bytes]] = field(default_factory=dict)
    identity: str = ""
    lazy: bool = False
    runtime: Optional[Runtime] = None
    http_connect_proxy_config: Optional[HttpConnectProxyConfig] = None

    def __post_init__(self) -> None:
        """Set extra defaults on unset properties."""
        if not self.identity:
            self.identity = f"{os.getpid()}@{socket.gethostname()}"
        if self.use_paydantic_dataconverter:
            self.data_converter = DataConverter(payload_converter_class=PydanticPayloadConverter)


class TemporalClientMiddleware:
    """Middleware providing Temporal client integration."""

    def __init__(self, config: TemporalClientConfig):
        """Initialize middleware with config."""
        self.config = config
        self._client: Optional[Client] = None

    async def init(self) -> Client:
        """Initialize and return Temporal client."""
        if self._client is None:
            self._client = await Client.connect(
                target_host=self.config.target_host,
                namespace=self.config.namespace,
                api_key=self.config.api_key,
                data_converter=self.config.data_converter,
                plugins=self.config.plugins,
                interceptors=self.config.interceptors,
                default_workflow_query_reject_condition=self.config.default_workflow_query_reject_condition,
                tls=self.config.tls,
                retry_config=self.config.retry_config,
                keep_alive_config=self.config.keep_alive_config,
                rpc_metadata=self.config.rpc_metadata,
                identity=self.config.identity,
                lazy=self.config.lazy,
                http_connect_proxy_config=self.config.http_connect_proxy_config,
                runtime=self.config.runtime,
            )

    async def get_client(self, timeout: float = 5.0, max_retries: int = 3) -> Client:
        async def _get_client(self) -> Client:
            """Get initialized Temporal client."""
            retry_count = 0
            if self._client is None:
                await self.init()

            if self._client:
                connected = await self._client.service_client.check_health()

            while retry_count < max_retries:
                try:
                    connected = await self._client.service_client.check_health()
                    if connected:
                        return self._client
                except Exception:
                    retry_count += 1
        return self._get_client()