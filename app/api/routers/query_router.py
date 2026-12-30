from fastapi import APIRouter
from fastapi.params import Depends
from starlette.responses import StreamingResponse

from app.api.dependencies import get_query_service
from app.api.schemas.query_schema import QuerySchema
from app.services.query_service import QueryService

query_router = APIRouter()


@query_router.post("/api/query")
async def query(
    #query是前端提的问题，JSON的形式，所以后端需要用封装，以此接收前端的JSON数据
    #如果只是query:str 那么会用?query的形式拼接在路径后面
    query: QuerySchema,
    #def f(x: int = 5):     # 你不传 x，就用 5
    #query_service这个参数我不传，FastAPI自己去调 `get_query_service` 造一个塞进来
    query_service: QueryService = Depends(get_query_service)
):
    return StreamingResponse(
        #不传query_service
        #`text/event-stream` 是给浏览器和网关看的标签；只要走 SSE 协议就写它
        query_service.query(query.query), media_type="text/event-stream"
    )
