"""
Life Archive — Pydantic V2 schemas (all dimensions).
"""
from app.schemas.entry import EntryCreate, EntryUpdate, EntryOut, EntryBrief, TimelineResponse
from app.schemas.tag import TagCreate, TagOut
from app.schemas.media import MediaOut
from app.schemas.api import QuickCapture, QuickCaptureResponse, APIStatsResponse

# Book/Reading
from app.schemas.book import BookCreate, BookUpdate, BookOut
# Movie/Show
from app.schemas.movie_show import MovieShowCreate, MovieShowUpdate, MovieShowOut
# Music
from app.schemas.music import (
    MusicAlbumCreate, MusicAlbumOut,
    MusicTrackCreate, MusicTrackUpdate, MusicTrackOut,
    MusicConcertCreate, MusicConcertOut,
)
# Job/Project
from app.schemas.job import JobCreate, JobUpdate, JobOut, ProjectCreate, ProjectUpdate, ProjectOut
# Finance
from app.schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseOut
# Health
from app.schemas.health import (
    HealthRecordCreate, HealthRecordUpdate, HealthRecordOut,
    CheckupCreate, CheckupUpdate, CheckupOut,
)
# Trip
from app.schemas.trip import TripCreate, TripUpdate, TripOut, TripLocationCreate, TripLocationOut
# Person
from app.schemas.person import PersonCreate, PersonUpdate, PersonOut, RelationshipMilestoneCreate, RelationshipMilestoneOut
# Goals/Habits
from app.schemas.goal import (
    GoalCreate, GoalUpdate, GoalOut,
    HabitCreate, HabitUpdate, HabitOut,
    HabitLogCreate, HabitLogOut,
)
# Extra dimensions
from app.schemas.extra import (
    TimeCapsuleCreate, TimeCapsuleUpdate, TimeCapsuleOut,
    HomeMoveCreate, HomeMoveUpdate, HomeMoveOut,
    HomeItemCreate, HomeItemUpdate, HomeItemOut,
    SkillCreate, SkillUpdate, SkillOut,
)

__all__ = [
    # Core
    "EntryCreate", "EntryUpdate", "EntryOut", "EntryBrief", "TimelineResponse",
    "TagCreate", "TagOut", "MediaOut",
    "QuickCapture", "QuickCaptureResponse", "APIStatsResponse",
    # Book
    "BookCreate", "BookUpdate", "BookOut",
    # Movie
    "MovieShowCreate", "MovieShowUpdate", "MovieShowOut",
    # Music
    "MusicAlbumCreate", "MusicAlbumOut",
    "MusicTrackCreate", "MusicTrackUpdate", "MusicTrackOut",
    "MusicConcertCreate", "MusicConcertOut",
    # Job
    "JobCreate", "JobUpdate", "JobOut",
    "ProjectCreate", "ProjectUpdate", "ProjectOut",
    # Expense
    "ExpenseCreate", "ExpenseUpdate", "ExpenseOut",
    # Health
    "HealthRecordCreate", "HealthRecordUpdate", "HealthRecordOut",
    "CheckupCreate", "CheckupUpdate", "CheckupOut",
    # Trip
    "TripCreate", "TripUpdate", "TripOut",
    "TripLocationCreate", "TripLocationOut",
    # Person
    "PersonCreate", "PersonUpdate", "PersonOut",
    "RelationshipMilestoneCreate", "RelationshipMilestoneOut",
    # Goal/Habit
    "GoalCreate", "GoalUpdate", "GoalOut",
    "HabitCreate", "HabitUpdate", "HabitOut",
    "HabitLogCreate", "HabitLogOut",
    # Extra
    "TimeCapsuleCreate", "TimeCapsuleUpdate", "TimeCapsuleOut",
    "HomeMoveCreate", "HomeMoveUpdate", "HomeMoveOut",
    "HomeItemCreate", "HomeItemUpdate", "HomeItemOut",
    "SkillCreate", "SkillUpdate", "SkillOut",
]
