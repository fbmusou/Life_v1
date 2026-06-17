"""
Life Archive — Entry Vector Model (冷数据表)

将庞大的向量数据从核心的 entry 表中剥离。
仅在执行 AI 相似度检索时才进行 JOIN 操作，极大提升日常时间线加载的性能。
"""

from sqlalchemy import Column, Integer, String, LargeBinary, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base

class EntryVector(Base):
    __tablename__ = "entry_vector"

    # 直接使用 entry_id 作为主键，确保绝对的 1:1 关系
    entry_id = Column(
        Integer, 
        ForeignKey("entry.id", ondelete="CASCADE"), 
        primary_key=True
    )
    
    embedding = Column(
        LargeBinary,
        nullable=False,
        comment="numpy float32 array serialised via .tobytes() — 768*4=3072 bytes for nomic-embed-text",
    )
    
    embedding_model = Column(
        String(100),
        nullable=True,
        comment="Model that produced this embedding (e.g. 'nomic-embed-text:v1.5')",
    )

    # 反向关联回 Entry
    entry = relationship("Entry", back_populates="vector")