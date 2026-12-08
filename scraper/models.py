import os
import uuid
from dotenv import load_dotenv
from sqlalchemy import Integer, String, create_engine
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://stopify:stopify_dev_password@localhost:5432/stopify",
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class Track(Base):
    __tablename__ = "tracks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    jamendo_id: Mapped[str] = mapped_column(
        String, nullable=False, index=True, unique=True
    )
    title: Mapped[str] = mapped_column(String, nullable=False, index=True)
    artists: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False)
    album: Mapped[str | None] = mapped_column(String, nullable=True)
    genre: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    release_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source: Mapped[str] = mapped_column(String, default="jamendo", nullable=False)
    minio_key: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    cover_url: Mapped[str | None] = mapped_column(String, nullable=True)

    def __repr__(self) -> str: #makes print(track) work instead of a mem addr
        return f"Track(id={self.id}, title={self.title!r})"


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("Tracks table created successfully.")