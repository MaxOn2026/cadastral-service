from sqlalchemy.orm import declarative_base, Mapped, mapped_column

Base = declarative_base()

class Query(Base):
    __tablename__ = 'query'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    cadastr_number: Mapped[int] = mapped_column()
    longitude: Mapped[float] = mapped_column()
    latitude: Mapped[float] = mapped_column()