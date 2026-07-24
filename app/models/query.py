from datetime import datetime, UTC

from sqlalchemy.orm import declarative_base, Mapped, mapped_column

Base = declarative_base()

class QueryRecord(Base):
    __tablename__ = 'query_record'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cadastral_number: Mapped[str] = mapped_column(max_length=15, nullable=False)
    longitude: Mapped[float] = mapped_column()
    latitude: Mapped[float] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(default=datetime.now(tz=UTC))
    result: Mapped[bool] = mapped_column(default=False)