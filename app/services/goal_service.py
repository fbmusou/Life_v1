"""
Life Archive — Service functions for goal/habit records.
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.goal import Goal, Habit, HabitLog
from app.schemas.goal import GoalCreate, GoalUpdate, HabitCreate, HabitUpdate, HabitLogCreate


def create_goal(db: Session, schema: GoalCreate) -> Goal:
    goal = Goal(**schema.model_dump())
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


def get_goal(db: Session, goal_id: int) -> Optional[Goal]:
    return db.query(Goal).filter(Goal.id == goal_id).first()


def update_goal(db: Session, goal: Goal, schema: GoalUpdate) -> Goal:
    for field, value in schema.model_dump(exclude_unset=True).items():
        setattr(goal, field, value)
    db.commit()
    db.refresh(goal)
    return goal


def list_goals(db: Session, category: Optional[str] = None,
               is_active: Optional[bool] = None, limit: int = 50):
    q = db.query(Goal)
    if category:
        q = q.filter(Goal.category == category)
    if is_active is not None:
        q = q.filter(Goal.is_active == is_active)
    return q.order_by(Goal.target_date.asc()).limit(limit).all()


def create_habit(db: Session, schema: HabitCreate) -> Habit:
    habit = Habit(**schema.model_dump())
    db.add(habit)
    db.commit()
    db.refresh(habit)
    return habit


def get_habit(db: Session, habit_id: int) -> Optional[Habit]:
    return db.query(Habit).filter(Habit.id == habit_id).first()


def update_habit(db: Session, habit: Habit, schema: HabitUpdate) -> Habit:
    for field, value in schema.model_dump(exclude_unset=True).items():
        setattr(habit, field, value)
    db.commit()
    db.refresh(habit)
    return habit


def list_habits(db: Session, limit: int = 50):
    return db.query(Habit).order_by(Habit.name).limit(limit).all()


def create_habit_log(db: Session, schema: HabitLogCreate) -> HabitLog:
    log = HabitLog(**schema.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)

    # Update streak
    if log.completed:
        habit = db.query(Habit).filter(Habit.id == log.habit_id).first()
        if habit:
            habit.streak_days += 1
            if habit.streak_days > habit.longest_streak:
                habit.longest_streak = habit.streak_days
            db.commit()
            db.refresh(habit)
    return log


def get_habit_logs(db: Session, habit_id: int, limit: int = 365):
    return db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id
    ).order_by(
        HabitLog.date.desc()
    ).limit(limit).all()
