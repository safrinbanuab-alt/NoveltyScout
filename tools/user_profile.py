"""User Profile storage and constraint manager tool."""

from typing import Optional
from tools.base import BaseTool, ToolResult
from models.schemas import UserProfile
from database.db import db_manager


class UserProfileStore(BaseTool):
    """Tool for reading and persisting user constraints and skill profiles."""

    name: str = "user_profile_store"
    description: str = "Retrieve or persist student/developer profile and project constraints. Args: idea_id (str), profile (optional UserProfile)"

    def execute(self, idea_id: str, profile: Optional[UserProfile] = None) -> ToolResult:
        if not idea_id:
            return ToolResult(
                success=False,
                data=None,
                error="An idea_id must be provided to access user profile.",
                source_tool=self.name,
            )

        if profile is not None:
            db_manager.save_user_profile(idea_id, profile)
            return ToolResult(
                success=True,
                data=profile.model_dump(),
                source_tool=self.name,
            )

        stored = db_manager.get_user_profile(idea_id)
        if stored:
            return ToolResult(
                success=True,
                data=stored.model_dump(),
                source_tool=self.name,
            )

        # Return default profile if not yet customized
        default_prof = UserProfile()
        return ToolResult(
            success=True,
            data=default_prof.model_dump(),
            source_tool=self.name,
        )


user_profile_store = UserProfileStore()
