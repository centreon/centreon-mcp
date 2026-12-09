from typing import ClassVar, Literal

from pydantic import Field

from centreon_mcp.utils.base import BaseParams
from centreon_mcp.utils.mixins.v25_10 import SetMixin


class CheckParams(BaseParams):
    model_type: Literal["check"] = "check"

    is_forced: bool = Field(
        True,
        description=(
            "When `is_forced` is True, the check is executed immediately regardless of the configured check interval."
            "Otherwise, the check is scheduled for the next available execution slot.)"
        ),
    )


class Check(SetMixin[CheckParams]):
    """
    Client of the Centreon `monitoring/resources/check` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/monitoring/resources/check"
    set_endpoint: ClassVar[str] = "api/latest/monitoring/resources/check"
    model_type: ClassVar[str] = "check"

    params_cls: ClassVar[type[CheckParams]] = CheckParams
