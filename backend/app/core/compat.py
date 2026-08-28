"""数据库类型兼容层：SQLite 使用 JSON 代替 JSONB。"""
from sqlalchemy import TypeDecorator, JSON


class FlexibleJSON(TypeDecorator):
    """兼容 PostgreSQL JSONB 和 SQLite JSON 的类型。"""
    impl = JSON
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            from sqlalchemy.dialects.postgresql import JSONB
            return dialect.type_descriptor(JSONB())
        return dialect.type_descriptor(JSON())
