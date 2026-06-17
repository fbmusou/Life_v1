"""
Life Archive — FTS5 full-text search virtual table + sync triggers

How it works:
  1. entry_fts is a VIRTUAL TABLE (FTS5) — stores only the inverted index.
  2. Triggers on the `entry` table keep entry_fts in sync with every INSERT,
     UPDATE, and DELETE.
  3. Triggers on `entry_tags` keep the tag_names column in sync when tags
     are added or removed from an entry.
  4. The `content` column in entry_fts is sourced from `entry.content_fts`,
     which is the jieba-segmented version of the raw markdown.  This is set
     by the Python service layer BEFORE the row is written to `entry`.
  5. Additional columns indexed from related dimension models:
     - dimension_title: book.title, movie.title, person.name, etc.
     - dimension_detail: author, director, company, category, etc.

FTS5 tokenizer: unicode61 (CJK bigram fallback) + prefix='2,3'
  → Chinese users typing 2+ hanzi chars will hit the prefix index.
"""

from sqlalchemy import text, Engine

from app.config import settings


# ────────────────────────────────────────────────────────────
#  FTS5 virtual table DDL (expanded for dimension models)
# ────────────────────────────────────────────────────────────
FTS5_CREATE = """
CREATE VIRTUAL TABLE IF NOT EXISTS entry_fts USING fts5(
    title,                    -- column 0: entry.title
    content,                  -- column 1: entry.content_fts (jieba)
    location_name,            -- column 2: entry.location_name
    tag_names,                -- column 3: GROUP_CONCAT of tag names
    dimension_title,          -- column 4: related model title/name
    dimension_detail,         -- column 5: author/director/company/category
    prefix = '{prefix}'
);
""".format(prefix=settings.FTS5_PREFIX_LENGTH)


# ────────────────────────────────────────────────────────────
#  Trigger: entry INSERT → entry_fts INSERT
# ────────────────────────────────────────────────────────────
FTS5_INSERT_TRIGGER = """
CREATE TRIGGER IF NOT EXISTS trg_entry_fts_insert
AFTER INSERT ON entry
BEGIN
    INSERT INTO entry_fts(rowid, title, content, location_name, tag_names, dimension_title, dimension_detail)
    VALUES (
        new.id,
        new.title,
        new.content_fts,
        new.location_name,
        (
            SELECT GROUP_CONCAT(t.name, ' ')
            FROM tag t
            JOIN entry_tags et ON t.id = et.tag_id
            WHERE et.entry_id = new.id
        ),
        '',
        ''
    );
END;
"""


# ────────────────────────────────────────────────────────────
#  Trigger: entry UPDATE → entry_fts UPDATE
# ────────────────────────────────────────────────────────────
FTS5_UPDATE_TRIGGER = """
CREATE TRIGGER IF NOT EXISTS trg_entry_fts_update
AFTER UPDATE ON entry
BEGIN
    UPDATE entry_fts SET
        title         = new.title,
        content       = new.content_fts,
        location_name = new.location_name,
        tag_names     = (
            SELECT GROUP_CONCAT(t.name, ' ')
            FROM tag t
            JOIN entry_tags et ON t.id = et.tag_id
            WHERE et.entry_id = new.id
        )
    WHERE rowid = new.id;
END;
"""


# ────────────────────────────────────────────────────────────
#  Trigger: entry DELETE → entry_fts DELETE
# ────────────────────────────────────────────────────────────
FTS5_DELETE_TRIGGER = """
CREATE TRIGGER IF NOT EXISTS trg_entry_fts_delete
AFTER DELETE ON entry
BEGIN
    DELETE FROM entry_fts WHERE rowid = old.id;
END;
"""


# ────────────────────────────────────────────────────────────
#  Trigger: entry_tags INSERT → refresh tag_names in entry_fts
# ────────────────────────────────────────────────────────────
FTS5_TAG_INSERT_TRIGGER = """
CREATE TRIGGER IF NOT EXISTS trg_entry_tags_fts_insert
AFTER INSERT ON entry_tags
BEGIN
    UPDATE entry_fts SET
        tag_names = (
            SELECT GROUP_CONCAT(t.name, ' ')
            FROM tag t
            JOIN entry_tags et ON t.id = et.tag_id
            WHERE et.entry_id = new.entry_id
        )
    WHERE rowid = new.entry_id;
END;
"""


# ────────────────────────────────────────────────────────────
#  Trigger: entry_tags DELETE → refresh tag_names in entry_fts
# ────────────────────────────────────────────────────────────
FTS5_TAG_DELETE_TRIGGER = """
CREATE TRIGGER IF NOT EXISTS trg_entry_tags_fts_delete
AFTER DELETE ON entry_tags
BEGIN
    UPDATE entry_fts SET
        tag_names = (
            SELECT GROUP_CONCAT(t.name, ' ')
            FROM tag t
            JOIN entry_tags et ON t.id = et.tag_id
            WHERE et.entry_id = old.entry_id
        )
    WHERE rowid = old.entry_id;
END;
"""


# ────────────────────────────────────────────────────────────
#  Dimension model triggers — keep dimension_title/detail in sync
# ────────────────────────────────────────────────────────────

# Helper SQL template for updating dimension fields in entry_fts
# This is executed by the service layer after creating/updating dimension records.
# We define it here as a callable so services can use it.

def _fts_dimension_update_sql():
    """Return the SQL to update dimension_title and dimension_detail in entry_fts."""
    return """
    UPDATE entry_fts SET
        dimension_title = COALESCE(
            (SELECT b.title FROM book b WHERE b.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT m.title FROM movie_show m WHERE m.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT mt.song_title FROM music_track mt WHERE mt.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT mc.artist FROM music_concert mc WHERE mc.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT p.name FROM person p WHERE p.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT g.title FROM goal g WHERE g.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT h.name FROM habit h WHERE h.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT tc.title FROM time_capsule tc WHERE tc.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT ti.name FROM trip ti WHERE ti.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT ji.company FROM job ji WHERE ji.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT hi.name FROM home_item hi WHERE hi.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT s.name FROM skill s WHERE s.entry_id = entry_fts.rowid), ''
        ),
        dimension_detail = COALESCE(
            (SELECT b.author FROM book b WHERE b.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT m.director FROM movie_show m WHERE m.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT mt.artist FROM music_track mt WHERE mt.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT ex.category FROM expense ex WHERE ex.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT hr.weight_kg FROM health_record hr WHERE hr.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT tr.destination FROM trip tr WHERE tr.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT p.relation FROM person p WHERE p.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT g.category FROM goal g WHERE g.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT h.frequency FROM habit h WHERE h.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT hm.address FROM home_move hm WHERE hm.entry_id = entry_fts.rowid), ''
        ) || '|' || COALESCE(
            (SELECT sk.category FROM skill sk WHERE sk.entry_id = entry_fts.rowid), ''
        )
    WHERE rowid IN (
        SELECT id FROM entry WHERE entry_type IN (
            'book','movie','music','concert','job','expense','income',
            'health','checkup','trip','person','goal','habit',
            'capsule','home_move','home_item','skill'
        )
    );
    """


# ────────────────────────────────────────────────────────────
#  All triggers in dependency order
# ────────────────────────────────────────────────────────────
_ALL_TRIGGERS = [
    FTS5_INSERT_TRIGGER,
    FTS5_UPDATE_TRIGGER,
    FTS5_DELETE_TRIGGER,
    FTS5_TAG_INSERT_TRIGGER,
    FTS5_TAG_DELETE_TRIGGER,
]


def create_fts5_tables(engine: Engine) -> None:
    """
    Idempotently create the FTS5 virtual table and all sync triggers.

    Called from database.init_db() during application startup.
    Safe to call multiple times — all statements use IF NOT EXISTS.
    """
    with engine.connect() as conn:
        conn.execute(text(FTS5_CREATE))
        for trigger_sql in _ALL_TRIGGERS:
            conn.execute(text(trigger_sql))
        conn.commit()
