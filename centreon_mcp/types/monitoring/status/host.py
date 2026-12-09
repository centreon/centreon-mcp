from typing import ClassVar, Literal

from pydantic import Field

from centreon_mcp.types.monitoring.status.base import BaseStatusCountView
from centreon_mcp.utils.base import BaseFilter
from centreon_mcp.utils.mixins.v25_10 import CountMixin


class HostStatusCountFilter(BaseFilter):
    model_type: Literal["host"] = "host"

    host_group_id: int | None = Field(default=None, serialization_alias="host_group.id $eq")
    host_group_name: str | None = Field(default=None, serialization_alias="host_group.name $lk")
    host_category_id: int | None = Field(default=None, serialization_alias="host_category.id $eq")
    host_category_name: str | None = Field(
        default=None, serialization_alias="host_category.name $lk"
    )


class HostStatusCountView(BaseStatusCountView):
    total: int
    pending: int
    up: int
    down: int
    unreachable: int


class HostStatusCount(CountMixin[HostStatusCountFilter, HostStatusCountView]):
    """
    Client of the Centreon `monitoring/hosts/status` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/monitoring/hosts/status"
    model_type: ClassVar[str] = "host"

    view_cls: ClassVar[type[HostStatusCountView]] = HostStatusCountView
    filter_cls: ClassVar[type[HostStatusCountFilter]] = HostStatusCountFilter
