"""
Life Archive — Service functions for extra dimensions (capsule, home, skill, movie, music, job).
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.movie_show import MovieShow
from app.models.music import MusicAlbum, MusicTrack, MusicConcert
from app.models.job import Job, Project
from app.models.capsule import TimeCapsule
from app.models.home import HomeMove, HomeItem
from app.models.skill import Skill


def create_movie(db: Session, entry_id: int, title: str, **kwargs) -> MovieShow:
    movie = MovieShow(entry_id=entry_id, title=title, **kwargs)
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


def list_movies(db: Session, status: Optional[str] = None, limit: int = 50):
    q = db.query(MovieShow)
    if status:
        q = q.filter(MovieShow.status == status)
    return q.order_by(MovieShow.updated_at.desc()).limit(limit).all()


def create_music_album(db: Session, title: str, artist: str, **kwargs) -> MusicAlbum:
    album = MusicAlbum(title=title, artist=artist, **kwargs)
    db.add(album)
    db.commit()
    db.refresh(album)
    return album


def create_music_track(db: Session, entry_id: int, song_title: str, **kwargs) -> MusicTrack:
    track = MusicTrack(entry_id=entry_id, song_title=song_title, **kwargs)
    db.add(track)
    db.commit()
    db.refresh(track)
    return track


def create_concert(db: Session, entry_id: int, artist: str, **kwargs) -> MusicConcert:
    concert = MusicConcert(entry_id=entry_id, artist=artist, **kwargs)
    db.add(concert)
    db.commit()
    db.refresh(concert)
    return concert


def create_job(db: Session, entry_id: int, company: str, **kwargs) -> Job:
    job = Job(entry_id=entry_id, company=company, **kwargs)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def create_project(db: Session, job_id: int, name: str, **kwargs) -> Project:
    proj = Project(job_id=job_id, name=name, **kwargs)
    db.add(proj)
    db.commit()
    db.refresh(proj)
    return proj


def create_capsule(db: Session, entry_id: int, title: str, content: str,
                   open_date, **kwargs) -> TimeCapsule:
    capsule = TimeCapsule(entry_id=entry_id, title=title, content=content,
                          open_date=open_date, **kwargs)
    db.add(capsule)
    db.commit()
    db.refresh(capsule)
    return capsule


def list_capsules(db: Session, is_opened: Optional[bool] = None, limit: int = 50):
    q = db.query(TimeCapsule)
    if is_opened is not None:
        q = q.filter(TimeCapsule.is_opened == is_opened)
    return q.order_by(TimeCapsule.open_date.asc()).limit(limit).all()


def create_home_move(db: Session, entry_id: int, address: str, date, **kwargs) -> HomeMove:
    move = HomeMove(entry_id=entry_id, address=address, date=date, **kwargs)
    db.add(move)
    db.commit()
    db.refresh(move)
    return move


def create_home_item(db: Session, entry_id: int, name: str, **kwargs) -> HomeItem:
    item = HomeItem(entry_id=entry_id, name=name, **kwargs)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def create_skill(db: Session, entry_id: int, name: str, **kwargs) -> Skill:
    skill = Skill(entry_id=entry_id, name=name, **kwargs)
    db.add(skill)
    db.commit()
    db.refresh(skill)
    return skill


def list_skills(db: Session, category: Optional[str] = None, limit: int = 50):
    q = db.query(Skill)
    if category:
        q = q.filter(Skill.category == category)
    return q.order_by(Skill.level.desc()).limit(limit).all()
