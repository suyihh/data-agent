from pydantic import BaseModel


#用类封装的前端的JSON数据
class QuerySchema(BaseModel):
    query: str
