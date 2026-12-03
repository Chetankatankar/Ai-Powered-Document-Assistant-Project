
from sqladmin import ModelView

from app.models import (
    Conversation, ChatMessage
)


# ============================================================
# 1. USER ADMIN
# ============================================================

class ConversationAdmin(ModelView, model=Conversation):
    column_list = "__all__"


# ============================================================
# 2. SENSOR ADMIN
# ============================================================

class ChatMessageAdmin(ModelView, model=ChatMessage):
    column_list = "__all__"


# ============================================================
# ALL ADMIN VIEWS
# ============================================================

all_views = [
    ConversationAdmin,
    ChatMessageAdmin
]
