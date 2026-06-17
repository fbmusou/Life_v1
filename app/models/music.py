"""
Music models — Album, Track, Concert. Links to Entry for review/content.

Usage: entry_type='music' for tracks, 'concert' for concerts.
"""
from datetime import date, datetime, timezone as dt_timezone
from sqlalchemy import (
    Column, Integer, String, Text, Date, Float, ForeignKey, DateTime, Index,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(dt_timezone.utc)


class MusicAlbum(Base):
    """Standalone album — referenced by tracks."""
    __tablename__ = "music_album"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(300), nullable=False)
    artist = Column(String(200), nullable=False)
    release_date = Column(Date, nullable=True)
    cover_path = Column(String(500), nullable=True)
    track_count = Column(Integer, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    tracks = relationship("MusicTrack", back_populates="album", cascade="all, delete-orphan")

    __table_args__ = (Index("idx_music_album_artist", "artist"),)

    def __repr__(self):
        return f"<MusicAlbum(title='{self.title}', artist='{self.artist}')>"


class MusicTrack(Base):
    """Individual song — links to Entry for review."""
    __tablename__ = "music_track"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)
    album_id = Column(Integer, ForeignKey("music_album.id", ondelete="SET NULL"), nullable=True)

    song_title = Column(String(300), nullable=False)
    artist = Column(String(200), nullable=True)
    duration_sec = Column(Integer, nullable=True)
    rating = Column(Integer, nullable=True)  # 1-5 stars
    lyric_excerpt = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="music_track", uselist=False)
    album = relationship("MusicAlbum", back_populates="tracks", uselist=False)

    __table_args__ = (
        Index("idx_music_track_artist", "artist"),
        Index("idx_music_track_rating", "rating"),
    )

    def __repr__(self):
        return f"<MusicTrack(song_title='{self.song_title}')>"


class MusicConcert(Base):
    """Concert/event memory — links to Entry for description/photos."""
    __tablename__ = "music_concert"

    id = Column(Integer, primary_key=True, autoincrement=True)
    entry_id = Column(Integer, ForeignKey("entry.id", ondelete="CASCADE"), nullable=False, unique=True)

    artist = Column(String(200), nullable=False)
    tour_name = Column(String(300), nullable=True)
    venue = Column(String(300), nullable=True)
    city = Column(String(100), nullable=True)
    date = Column(Date, nullable=True)
    ticket_price = Column(Float, nullable=True)
    setlist = Column(Text, nullable=True)  # comma-separated song list

    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    entry = relationship("Entry", back_populates="concert", uselist=False)

    __table_args__ = (
        Index("idx_music_concert_artist", "artist"),
        Index("idx_music_concert_city", "city"),
    )

    def __repr__(self):
        return f"<MusicConcert(artist='{self.artist}', date={self.date})>"
