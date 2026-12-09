from typing import ClassVar, Literal

from pydantic import Field

from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseView
from centreon_mcp.utils.mixins.v25_10 import ListMixin


class MonitoringServerOrder(BaseOrder):
    model_type: Literal["monitoring_server"] = "monitoring_server"

    field: Literal["id", "name", "running"] = "name"


class MonitoringServerFilter(BaseFilter):
    model_type: Literal["monitoring_server"] = "monitoring_server"

    monitoring_server_id: int | None = Field(default=None, serialization_alias="id $eq")
    monitoring_server_name: str | None = Field(default=None, serialization_alias="name $lk")
    monitoring_server_running: bool | None = Field(default=None, serialization_alias="running $eq")


class MonitoringServerView(BaseView):
    id: int
    name: str
    address: str | None = None
    description: str | None = None
    is_running: bool
    last_alive: int | None = None
    version: str | None = None


class MonitoringServer(
    ListMixin[MonitoringServerFilter, MonitoringServerOrder, MonitoringServerView],
):
    """
    Client of the Centreon `monitoring/servers` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/monitoring/servers"
    model_type: ClassVar[str] = "monitoring_server"

    view_cls: ClassVar[type[MonitoringServerView]] = MonitoringServerView
    order_cls: ClassVar[type[MonitoringServerOrder]] = MonitoringServerOrder
    filter_cls: ClassVar[type[MonitoringServerFilter]] = MonitoringServerFilter
