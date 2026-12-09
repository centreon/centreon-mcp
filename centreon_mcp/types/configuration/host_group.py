from typing import ClassVar, Literal

from pydantic import AliasPath, Field, field_validator

from centreon_mcp.utils.base import BaseFilter, BaseOrder, BaseParams, BaseView
from centreon_mcp.utils.mixins.v25_10 import (
    CreateMixin,
    DeleteMixin,
    ListMixin,
    PutMixin,
    ReadMixin,
)

DESCRIPTION = {
    "name": "Host group name",
    "alias": "Host group alias",
    "icon_id": "Define the image ID that should be associated with this host group",
    "geo_coords": "Geographical coordinates use by Centreon Map module to position element on map",
    "comment": "Comments on this host group",
    "hosts": "Hosts linked to this host group",
}


class HostGroupOrder(BaseOrder):
    model_type: Literal["host_group"] = "host_group"

    field: Literal["id", "name", "alias", "is_activated"] = "name"


class HostGroupFilter(BaseFilter):
    model_type: Literal["host_group"] = "host_group"

    host_group_id: int | None = Field(default=None, serialization_alias="id $eq")
    host_group_name: str | None = Field(default=None, serialization_alias="name $lk")
    host_group_alias: str | None = Field(default=None, serialization_alias="alias $lk")
    host_group_is_activated: bool | None = Field(
        default=None, serialization_alias="is_activated $eq"
    )


class HostGroupBaseParams(BaseParams):
    model_type: Literal["host_group"] = "host_group"

    alias: str | None = Field(default=None, description=DESCRIPTION["alias"])
    icon_id: int | None = Field(default=None, description=DESCRIPTION["icon_id"])
    geo_coords: str | None = Field(default=None, description=DESCRIPTION["geo_coords"])
    comment: str | None = Field(default=None, description=DESCRIPTION["comment"])
    hosts: list[int] | None = Field(default=None, description=DESCRIPTION["hosts"])


class HostGroupPartialParams(HostGroupBaseParams):
    name: str | None = Field(default=None, description=DESCRIPTION["name"])


class HostGroupFullParams(HostGroupBaseParams):
    name: str = Field(description=DESCRIPTION["name"])


class HostGroupView(BaseView):
    id: int
    name: str
    alias: str | None = None
    icon_id: int | None = Field(default=None, validation_alias=AliasPath("icon", "id"))
    geo_coords: str | None = None
    comment: str | None = None
    is_activated: bool
    enabled_hosts_count: int | None = None
    disabled_hosts_count: int | None = None
    hosts: list[int] = Field(default_factory=list)

    @field_validator("hosts", mode="before")
    @classmethod
    def validate_hosts(cls, hosts: list[dict]) -> list[int]:
        """
        Convert list of Link to list of int to be aligned with params.
        """
        return [host["id"] for host in hosts]


class HostGroup(
    CreateMixin[HostGroupFullParams],
    PutMixin[HostGroupPartialParams, HostGroupFullParams, HostGroupView],
    DeleteMixin,
    ReadMixin[HostGroupView],
    ListMixin[HostGroupFilter, HostGroupOrder, HostGroupView],
):
    """
    Client of the Centreon `configuration/hosts/groups` endpoint.
    """

    endpoint: ClassVar[str] = "api/latest/configuration/hosts/groups"
    model_type: ClassVar[str] = "host_group"

    view_cls: ClassVar[type[HostGroupView]] = HostGroupView
    order_cls: ClassVar[type[HostGroupOrder]] = HostGroupOrder
    filter_cls: ClassVar[type[HostGroupFilter]] = HostGroupFilter
    full_params_cls: ClassVar[type[HostGroupFullParams]] = HostGroupFullParams
    partial_params_cls: ClassVar[type[HostGroupPartialParams]] = HostGroupPartialParams
