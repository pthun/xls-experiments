from pydantic import BaseModel, Field


class HelloRequest(BaseModel):
    """Request model for the /hello endpoint."""

    name: str = Field(min_length=1, description="Name to greet")


class HelloResponse(BaseModel):
    """Response model for the /hello endpoint."""

    message: str


