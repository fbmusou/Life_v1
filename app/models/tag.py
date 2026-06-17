"""
Life Archive — Tag model + entry_tags association table

Tags are lightweight labels attached to entries via a many-to-many
junction table.  The association table row INSERT / DELETE triggers
refresh the FTS5 tag_names column automatically.
"""

from datetime import datetime, timezone as dt_timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Table,
)
from sqlalchemy.orm import relationship

from app.database import Base


# ────────────────────────────────────────────────────────────
#  Many-to-many junction table
# ────────────────────────────────────────────────────────────
entry_tags = Table(
    "entry_tags",
    Base.metadata,
    Column(
        "entry_id",
        Integer,
        ForeignKey("entry.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "tag_id",
        Integer,
        ForeignKey("tag.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


# ────────────────────────────────────────────────────────────
#  Tag model
# ────────────────────────────────────────────────────────────
class Tag(Base):
    __tablename__ = "tag"

    id = Column(Integer, primary_key=True, autoincrement=True)

    name = Column(
        String(50),
        nullable=False,
        unique=True,
        comment="Display name (e.g. '旅行', '工作', '阅读')",
    )
    slug = Column(
        String(50),
        nullable=False,
        unique=True,
        comment="URL-friendly identifier (auto-generated from name)",
    )
    color = Column(
        String(7),
        nullable=True,
        comment="Hex colour for UI badge (e.g. '#FF5733')",
    )
    description = Column(
        String(200),
        nullable=True,
        comment="Short explanation of what this tag represents",
    )
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(dt_timezone.utc),
    )

    # ──────────────────────────────────────────────
    #  Relationships
    # ──────────────────────────────────────────────
    entries = relationship(
        "Entry",
        secondary="entry_tags",
        back_populates="tags",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Tag(id={self.id}, name='{self.name}')>"