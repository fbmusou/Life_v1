"""
Entry type definitions — canonical list of all entry_type values,
labels, icons, and color classes used throughout the app.

Single source of truth for frontend templates and backend validation.
"""

# All valid entry_type values
ENTRY_TYPES = [
    # Original types
    "note", "journal", "milestone", "dream", "idea", "travel",
    # Reading & watching
    "book", "movie", "music", "concert",
    # Career
    "job", "project",
    # Finance
    "expense", "income",
    # Health
    "health", "checkup",
    # Travel (extended)
    "trip",
    # People
    "person",
    # Growth
    "goal", "habit",
    # Time capsule
    "capsule",
    # Home
    "home_move", "home_item", "skill",
]

# Display labels (Chinese)
ENTRY_TYPE_LABELS = {
    "note": "碎片",
    "journal": "日记",
    "milestone": "里程碑",
    "dream": "梦境",
    "idea": "灵感",
    "travel": "旅行",
    "book": "读书笔记",
    "movie": "影视",
    "music": "音乐",
    "concert": "演唱会",
    "job": "工作",
    "project": "项目",
    "expense": "支出",
    "income": "收入",
    "health": "健康",
    "checkup": "体检",
    "trip": "旅行",
    "person": "人物",
    "goal": "目标",
    "habit": "习惯",
    "capsule": "时间胶囊",
    "home_move": "搬家",
    "home_item": "物品",
    "skill": "技能",
}

# Icons (emoji)
ENTRY_TYPE_ICONS = {
    "note": "📝",
    "journal": "📖",
    "milestone": "🏆",
    "dream": "🌙",
    "idea": "💡",
    "travel": "✈️",
    "book": "📚",
    "movie": "🎬",
    "music": "🎵",
    "concert": "🎤",
    "job": "💼",
    "project": "🚀",
    "expense": "💸",
    "income": "💰",
    "health": "🏃",
    "checkup": "🩺",
    "trip": "🗺️",
    "person": "👥",
    "goal": "🎯",
    "habit": "🔄",
    "capsule": "🌱",
    "home_move": "🏠",
    "home_item": "📦",
    "skill": "⚡",
}

# Color classes for badges (Tailwind)
ENTRY_TYPE_COLORS = {
    "note": "bg-blue-50 text-blue-600",
    "journal": "bg-indigo-50 text-indigo-600",
    "milestone": "bg-amber-50 text-amber-600",
    "dream": "bg-purple-50 text-purple-600",
    "idea": "bg-yellow-50 text-yellow-600",
    "travel": "bg-teal-50 text-teal-600",
    "book": "bg-green-50 text-green-600",
    "movie": "bg-rose-50 text-rose-600",
    "music": "bg-pink-50 text-pink-600",
    "concert": "bg-fuchsia-50 text-fuchsia-600",
    "job": "bg-slate-50 text-slate-600",
    "project": "bg-cyan-50 text-cyan-600",
    "expense": "bg-red-50 text-red-600",
    "income": "bg-emerald-50 text-emerald-600",
    "health": "bg-lime-50 text-lime-600",
    "checkup": "bg-orange-50 text-orange-600",
    "trip": "bg-sky-50 text-sky-600",
    "person": "bg-violet-50 text-violet-600",
    "goal": "bg-orange-50 text-orange-600",
    "habit": "bg-teal-50 text-teal-600",
    "capsule": "bg-indigo-50 text-indigo-600",
    "home_move": "bg-stone-50 text-stone-600",
    "home_item": "bg-zinc-50 text-zinc-600",
    "skill": "bg-amber-50 text-amber-600",
}


def get_type_label(entry_type: str) -> str:
    """Get display label for an entry type."""
    return ENTRY_TYPE_LABELS.get(entry_type, entry_type)


def get_type_icon(entry_type: str) -> str:
    """Get emoji icon for an entry type."""
    return ENTRY_TYPE_ICONS.get(entry_type, "📝")


def get_type_color(entry_type: str) -> str:
    """Get badge color class for an entry type."""
    return ENTRY_TYPE_COLORS.get(entry_type, "bg-gray-50 text-gray-600")


def is_valid_type(entry_type: str) -> bool:
    """Check if entry_type is in the allowed list."""
    return entry_type in ENTRY_TYPES
