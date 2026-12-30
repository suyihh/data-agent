from dataclasses import dataclass
from typing import Any


'''
读 / 写数据库元数据时用 `ColumnInfoMySQL`；
后续 Agent 流程、大模型入参、向量相关逻辑流转，使用 `ColumnInfo`。
'''
#上游大模型、Graph使用ColumnInfo
@dataclass
class ColumnInfo:
    id: str
    name: str
    type: str
    role: str
    examples: list[Any]
    description: str
    alias: list[str]
    table_id: str
