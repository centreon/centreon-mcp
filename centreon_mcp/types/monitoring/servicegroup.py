from typing import ClassVar, Literal

from pydantic import Field

from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseView, HostState
from centreon_mcp.utils.mixins.v25_10 import ListMixin


class ServiceGroupOrder(BaseOrder):
    model_type: Literal["service_group"] = "service_group"

    field: Literal[
        "name",
        "host.name",
        "host.alias",
        "host.address",
        "host.state",
        "service.name",
        "service.display_name",
    ] = "name"


class ServiceGroupFilter(BaseFilter):
    model_type: Literal["service_group"] = "service_group"

    host_id: int | None = Field(default=None, serialization_alias="host.id $eq")
    host_name: str | None = Field(default=None, serialization_alias="host.name $lk")
    host_alias: str | None = Field(default=None, serialization_alias="host.alias $lk")
    host_address: str | None = Field(default=None, serialization_alias="host.address $lk")
    host_state: HostState | None = Field(default=None, serialization_alias="host.state $eq")
    poller_id: int | None = Field(default=None, serialization_alias="poller.id $eq")
    host_group_id: int | None = Field(default=None, serialization_alias="host_group.id $eq")
    service_group_id: int | None = Field(default=None, serialization_alias="id $eq")
    service_group_name: str | None = Field(default=None, serialization_alias="name $lk")
    service_name: str | None = Field(default=None, serialization_alias="service.name $lk")
    service_display_name: str | None = Field(
        default=None, serialization_alias="service.display_name $lk"
    )
    host_group_name: str | None = Field(default=None, serialization_alias="host_group.name $lk")


class ServiceGroupView(BaseView):
    id: int
    name: str


class ServiceGroup(ListMixin[ServiceGroupFilter, ServiceGroupOrder, ServiceGroupView]):
    """
    Client of the Centreon `monitoring/servicegroups` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/monitoring/servicegroups"
    model_type: ClassVar[str] = "service_group"

    view_cls: ClassVar[type[ServiceGroupView]] = ServiceGroupView
    order_cls: ClassVar[type[ServiceGroupOrder]] = ServiceGroupOrder
    filter_cls: ClassVar[type[ServiceGroupFilter]] = ServiceGroupFilter
