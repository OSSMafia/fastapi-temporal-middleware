import json
from typing import Any

from temporalio import workflow
from temporalio.api.common.v1 import Payload
from temporalio.converter import (
    DataConverter,
    CompositePayloadConverter,
    DefaultPayloadConverter,
    JSONPlainPayloadConverter,
)

from fastapi.encoders import jsonable_encoder

with workflow.unsafe.imports_passed_through():
    from datetime import datetime


class PydanticJSONPayloadConverter(JSONPlainPayloadConverter):
    def to_payload(self, value: Any) -> Payload:
        return Payload(
            metadata={"encoding": self.encoding.encode()},
            data=json.dumps(value, separators=(",", ":"), sort_keys=True, default=jsonable_encoder).encode(),
        )

    def from_payload(self, payload: Payload, type_hint: type | None = None) -> Any:
        if type_hint is datetime:
            data = json.loads(payload.data.decode())
            return datetime.fromisoformat(data)
        return super().from_payload(payload, type_hint)


class PydanticPayloadConverter(CompositePayloadConverter):
    def __init__(self) -> None:
        super().__init__(
            *(
                (c if not isinstance(c, JSONPlainPayloadConverter) else PydanticJSONPayloadConverter())
                for c in DefaultPayloadConverter.default_encoding_payload_converters
            )
        )
