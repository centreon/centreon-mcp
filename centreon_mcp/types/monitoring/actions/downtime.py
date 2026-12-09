from datetime import datetime
from typing import ClassVar, Literal

from pydantic import Field

from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseParams, BaseView, HostState
from centreon_mcp.utils.mixins.v25_10 import DeleteMixin, ListMixin, SetMixin


class DowntimeOrder(BaseOrder):
    model_type: Literal["downtime"] = "downtime"

    field: Literal[
        "id",
        "host.id",
        "host.name",
        "host.alias",
        "host.address",
        "host.state",
        "start_time",
        "end_time",
        "entry_time",
        "deletion_time",
    ] = "id"


class DowntimeFilter(BaseFilter):
    model_type: Literal["downtime"] = "downtime"

    host_id: int | None = Field(default=None, serialization_alias="host.id $eq")
    host_name: str | None = Field(default=None, serialization_alias="host.name $lk")
    host_alias: str | None = Field(default=None, serialization_alias="host.alias $lk")
    host_address: str | None = Field(default=None, serialization_alias="host.address $lk")
    host_state: HostState | None = Field(default=None, serialization_alias="host.state $eq")
    is_fixed: bool | None = Field(default=None, serialization_alias="is_fixed $eq")
    is_cancelled: bool | None = Field(default=None, serialization_alias="is_cancelled $eq")
    poller_id: int | None = Field(default=None, serialization_alias="poller.id $eq")


class DowntimeParams(BaseParams):
    model_type: Literal["downtime"] = "downtime"

    start_time: datetime
    end_time: datetime
    is_fixed: bool
    duration: int
    comment: str
    with_services: bool


class DowntimeView(BaseView):
    id: int
    author_id: int | None = None
    author_name: str
    host_id: int
    service_id: int | None = None
    poller_id: int
    comment: str
    duration: int | None = None
    entry_time: datetime | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    deletion_time: datetime | None = None
    actual_start_time: datetime | None = None
    actual_end_time: datetime | None = None
    is_started: bool
    is_fixed: bool
    is_cancelled: bool


class Downtime(
    ListMixin[DowntimeFilter, DowntimeOrder, DowntimeView],
    SetMixin[DowntimeParams],
    DeleteMixin,
):
    """
    Client of the Centreon `monitoring/downtimes` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/monitoring/downtimes"
    set_endpoint: ClassVar[str] = "api/latest/monitoring/resources/downtime"
    model_type: ClassVar[str] = "downtime"

    view_cls: ClassVar[type[DowntimeView]] = DowntimeView
    order_cls: ClassVar[type[DowntimeOrder]] = DowntimeOrder
    filter_cls: ClassVar[type[DowntimeFilter]] = DowntimeFilter
    params_cls: ClassVar[type[DowntimeParams]] = DowntimeParams
