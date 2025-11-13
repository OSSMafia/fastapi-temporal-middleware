from fastapi_temporal_middleware import TemporalClientConfig, TemporalClientMiddleware, Client
from fastapi_temporal_middleware.depends import get_temporal_client
from fastapi import Depends
from fastapi import FastAPI
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan for Temporal client middleware."""

    app.state = TemporalClientMiddleware(
        TemporalClientConfig(
            use_paydantic_dataconverter=True,
        )
    )
    yield


app = FastAPI()

@app.get("/test")
async def test_endpoint(temporal_client: Client = Depends(get_temporal_client)):
    await temporal_client.start_workflow("TestWorkflow", id="test-workflow-id")
    return {"status": "Temporal client is ready"}