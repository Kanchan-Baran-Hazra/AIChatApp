from fastapi import APIRouter

api_test=APIRouter()

@api_test.get('/')
async def api_test_fn() ->str:
    return "Server is running..."