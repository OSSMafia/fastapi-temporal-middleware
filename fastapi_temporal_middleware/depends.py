from fastapi import Request, HTTPException
from . import TemporalClientMiddleware


async def get_temporal_client(request: Request):
    if isinstance(request.app.state, TemporalClientMiddleware):
        return request.app.state
    else:
        