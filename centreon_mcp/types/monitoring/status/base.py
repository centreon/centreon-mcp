from typing import Any

from pydantic import model_validator

from centreon_mcp.utils.base import BaseView


class BaseStatusCountView(BaseView):
    @model_validator(mode="before")
    @classmethod
    def flatten(cls, data: dict[str, Any]):
        return {
            "total": data.pop("total"),
            **{status: count["total"] for status, count in data.items()},
        }
