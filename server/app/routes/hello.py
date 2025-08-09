from fastapi import APIRouter

from shared.types import HelloRequest, HelloResponse


router = APIRouter(tags=["hello"])


@router.post("/hello", response_model=HelloResponse)
async def hello(request: HelloRequest) -> HelloResponse:
    message = f"Hello, {request.name}!"
    return HelloResponse(message=message)


