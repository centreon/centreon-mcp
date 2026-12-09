from datetime import UTC, datetime
from typing import ClassVar, Literal

from pydantic import Field

from centreon_mcp.utils.base import BaseParams, BaseResource
from centreon_mcp.utils.mixins.v25_10 import SetMixin
from centreon_mcp.utils.request import request


class CommentParams(BaseParams):
    model_type: Literal["comment"] = "comment"

    comment: str
    date: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))


class Comment(SetMixin[CommentParams]):
    """
    Client of the Centreon `monitoring/resources/comments` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/monitoring/resources/comments"
    set_endpoint: ClassVar[str] = "api/latest/monitoring/resources/comments"
    model_type: ClassVar[str] = "comment"

    params_cls: ClassVar[type[CommentParams]] = CommentParams

    @classmethod
    async def set(cls, params: CommentParams, resources: list[BaseResource]) -> bool:
        """
        Create a comment on multiple resources.
        Return True if successful; otherwise, raise an exception.
        """
        payload = {
            "resources": [
                {
                    **params.model_dump(mode="json", exclude_none=True, exclude={"model_type"}),
                    **resource.dump(),
                }
                for resource in resources
            ]
        }
        await request("POST", cls.set_endpoint, payload=payload)
        return True
