"""
Life Archive — Service layer (all dimensions).
"""
from app.services.entry_service import (
    create_entry, update_entry, delete_entry, get_entry,
    list_entries, get_timeline, toggle_favorite, quick_capture,
)
from app.services.media_service import save_media, get_media, delete_media
from app.services.search_service import search_entries

# Dimension services
from app.services.book_service import create_book, get_book, get_book_by_entry, update_book, list_books
from app.services.expense_service import (
    create_expense, get_expense, update_expense, list_expenses, get_monthly_summary,
)
from app.services.health_service import (
    create_health_record, get_health_record, update_health_record, list_health_records,
    create_checkup, get_checkup, update_checkup, list_checkups,
)
from app.services.trip_service import create_trip, get_trip, update_trip, list_trips, create_trip_location
from app.services.person_service import (
    create_person, get_person, update_person, list_people,
    create_milestone, get_milestones,
)
from app.services.goal_service import (
    create_goal, get_goal, update_goal, list_goals,
    create_habit, get_habit, update_habit, list_habits,
    create_habit_log, get_habit_logs,
)
from app.services.extra_service import (
    create_movie, list_movies,
    create_music_album, create_music_track, create_concert,
    create_job, create_project,
    create_capsule, list_capsules,
    create_home_move, create_home_item,
    create_skill, list_skills,
)
from app.services.report_service import get_yearly_report, get_all_years_available

__all__ = [
    # Core
    "create_entry", "update_entry", "delete_entry", "get_entry",
    "list_entries", "get_timeline", "toggle_favorite", "quick_capture",
    "save_media", "get_media", "delete_media",
    "search_entries",
    # Book
    "create_book", "get_book", "get_book_by_entry", "update_book", "list_books",
    # Expense
    "create_expense", "get_expense", "update_expense", "list_expenses", "get_monthly_summary",
    # Health
    "create_health_record", "get_health_record", "update_health_record", "list_health_records",
    "create_checkup", "get_checkup", "update_checkup", "list_checkups",
    # Trip
    "create_trip", "get_trip", "update_trip", "list_trips", "create_trip_location",
    # Person
    "create_person", "get_person", "update_person", "list_people",
    "create_milestone", "get_milestones",
    # Goal/Habit
    "create_goal", "get_goal", "update_goal", "list_goals",
    "create_habit", "get_habit", "update_habit", "list_habits",
    "create_habit_log", "get_habit_logs",
    # Extra
    "create_movie", "list_movies",
    "create_music_album", "create_music_track", "create_concert",
    "create_job", "create_project",
    "create_capsule", "list_capsules",
    "create_home_move", "create_home_item",
    "create_skill", "list_skills",
    "get_yearly_report", "get_all_years_available",
]
