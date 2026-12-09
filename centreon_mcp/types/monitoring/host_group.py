from typing import ClassVar, Literal

from pydantic import Field

from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseView, HostState
from centreon_mcp.utils.mixins.v25_10 import ListMixin


class HostGroupOrder(BaseOrder):
    model_type: Literal["host_group"] = "host_group"

    field: Literal["name", "host.name", "host.alias", "host.address", "host.state"] = "host.name"


class HostGroupFilter(BaseFilter):
    model_type: Literal["host_group"] = "host_group"

    host_id: int | None = Field(default=None, serialization_alias="host.id $eq")
    host_name: str | None = Field(default=None, serialization_alias="host.name $lk")
    host_alias: str | None = Field(default=None, serialization_alias="host.alias $lk")
    host_address: str | None = Field(default=None, serialization_alias="host.address $lk")
    host_state: HostState | None = Field(default=None, serialization_alias="host.state $eq")
    poller_id: int | None = Field(default=None, serialization_alias="poller.id $eq")
    host_group_id: int | None = Field(default=None, serialization_alias="id $eq")
    host_group_name: str | None = Field(default=None, serialization_alias="name $lk")


class HostGroupView(BaseView):
    id: int
    name: str


class HostGroup(ListMixin[HostGroupFilter, HostGroupOrder, HostGroupView]):
    """
    Client of the Centreon `monitoring/hostgroups` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/monitoring/hostgroups"
    model_type: ClassVar[str] = "host_group"

    view_cls: ClassVar[type[HostGroupView]] = HostGroupView
    order_cls: ClassVar[type[HostGroupOrder]] = HostGroupOrder
    filter_cls: ClassVar[type[HostGroupFilter]] = HostGroupFilter
