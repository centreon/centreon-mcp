from typing import ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field

from centreon_mcp.utils.base import (
    LIKE_OPERATORS,
    BaseFilter,
    BaseOrder,
    BaseParams,
    BaseView,
    Link,
)
from centreon_mcp.utils.mixins.v26_10 import CreateMixin, DeleteMixin, ListMixin, PatchMixin

ENABLEMENT = (
    '"true" or "false"; "use_default" leaves the setting to the host templates (and, past them, '
    "to the monitoring engine default)"
)
NOTIFICATION_INHERITANCE = (
    "Only used when notification inheritance for hosts and services is set to vertical "
    "inheritance only. When enabled, the {} definition will not override the definitions on "
    "template levels, it will be appended instead."
)

DESCRIPTION = {
    "order": "Hosts cannot be sorted on this Centreon API version: any order is refused.",
    "poller_id": "ID of the host's monitoring server",
    "name": "Host name",
    "address": "IP or domain of the host",
    "alias": "Host alias",
    "snmp_community": "Community of the SNMP agent",
    "snmp_version": "Version of the SNMP agent.",
    "severity_id": "Host severity ID of the host",
    "activated": "Whether the host is enabled",
    "host_group_ids": (
        "Host group IDs of the host. On update, replaces the current ones; an empty list "
        "removes them all."
    ),
    "category_ids": (
        "Host category IDs of the host. On update, replaces the current ones; an empty list "
        "removes them all."
    ),
    "template_ids": (
        "Parent host template IDs of the host, in inheritance priority order. On update, replaces "
        "the current ones; an empty list removes them all."
    ),
    "extended_informations": "Additional information about the host",
    "geo_coordinates": "Geographic coordinates of the host",
    "comment": "Comment for this host",
    "check_options": "Check command and macros of the host",
    "command_id": "Check command ID. Must be of type 'Check'.",
    "args": (
        "Ordered check command arguments. On update, replaces the current ones; an empty list "
        "clears them."
    ),
    "macros": (
        "Macros of the host. If multiple macros are defined with the same name, only the last one "
        "will be saved."
    ),
    "macro_name": "Name of the macro",
    "macro_value": "Value of the macro",
    "macro_is_password": "Indicates whether the macro value is a password or not",
    "scheduling_options": "Check scheduling of the host",
    "max_check_attempts": "Define the number of times that the monitoring engine will retry the host check command if it returns any non-OK state",
    "normal_check_interval": (
        "Define the number of 'time units' between regularly scheduled checks of the host."
        "With the default time unit of 60s, this number will mean multiples of 1 minute."
    ),
    "retry_check_interval": (
        "Define the number of 'time units' to wait before scheduling a re-check for this host after a non-UP state was detected."
        "With the default time unit of 60s, this number will mean multiples of 1 minute."
        "Once the host has been retried max_check_attempts times without a change in its status, it will revert to being scheduled at its 'normal' check interval rate."
    ),
    "active_check_enabled": f"Whether active checks are enabled: {ENABLEMENT}",
    "passive_check_enabled": f"Whether passive checks are enabled: {ENABLEMENT}",
    "notifications": "Notification settings of the host",
    "enabled": f"Whether notifications are enabled: {ENABLEMENT}",
    "contact_additive_inheritance": NOTIFICATION_INHERITANCE.format("contact"),
    "contact_group_additive_inheritance": NOTIFICATION_INHERITANCE.format("contactgroup"),
    "first_delay": (
        "Define the number of 'time units' to wait before sending out the first alert notification when this host enters a non-UP state."
        "With the default time unit of 60s, this number will mean multiples of 1 minute."
    ),
    "recovery_delay": (
        "Define the number of 'time units' to wait before sending out the recovery notification when this host enters an UP state."
        "With the default time unit of 60s, this number will mean multiples of 1 minute."
    ),
    "data_processing": "Freshness, flapping, acknowledgement and event handler settings of the host",
    "acknowledgment_timeout": "Specify a duration of acknowledgement for this host.",
    "check_freshness": f"Whether freshness is checked: {ENABLEMENT}",
    "freshness_threshold": "Specify the freshness threshold (in seconds) for this host.",
    "flap_detection_enabled": f"Whether flap detection is enabled: {ENABLEMENT}",
    "low_flap_threshold": "Specify the low state change threshold used in flap detection for this host",
    "high_flap_threshold": "Specify the high state change threshold used in flap detection for this host",
    "event_handler_command_id": "Event handler command ID",
    "event_handler_args": (
        "Ordered event handler command arguments. On update, replaces the current ones; an empty "
        "list clears them."
    ),
}

Enablement = Literal["false", "true", "use_default"]


class HostOrder(BaseOrder):
    model_type: Literal["host"] = "host"

    field: Literal["name"] = Field("name", description=DESCRIPTION["order"])


class HostFilter(BaseFilter):
    model_type: Literal["host"] = "host"

    host_name: str | None = Field(
        default=None, serialization_alias="name[lk]", description=LIKE_OPERATORS["$lk"]
    )
    host_template_id: int | None = Field(default=None, serialization_alias="template_id")
    host_group_id: int | None = Field(default=None, serialization_alias="group_id")
    poller_id: int | None = Field(default=None, serialization_alias="poller_id")
    is_activated: bool | None = Field(default=None, serialization_alias="activated")


class HostMacro(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(description=DESCRIPTION["macro_name"])
    value: str | None = Field(None, description=DESCRIPTION["macro_value"])
    is_password: bool = Field(False, description=DESCRIPTION["macro_is_password"])


class HostExtendedInformations(BaseModel):
    model_config = ConfigDict(extra="forbid")

    geo_coordinates: str | None = Field(None, description=DESCRIPTION["geo_coordinates"])
    comment: str | None = Field(None, description=DESCRIPTION["comment"])


class HostCheckOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    command_id: int | None = Field(None, description=DESCRIPTION["command_id"])
    args: list[str] | None = Field(None, description=DESCRIPTION["args"])
    macros: list[HostMacro] | None = Field(None, description=DESCRIPTION["macros"])


class HostCheckOptionsUpdate(BaseModel):
    # Macros cannot be updated: refuse them rather than silently dropping them
    model_config = ConfigDict(extra="forbid")

    command_id: int | None = Field(None, description=DESCRIPTION["command_id"])
    args: list[str] | None = Field(None, description=DESCRIPTION["args"])


class HostSchedulingOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_check_attempts: int | None = Field(
        None, ge=1, description=DESCRIPTION["max_check_attempts"]
    )
    normal_check_interval: int | None = Field(
        None, ge=1, description=DESCRIPTION["normal_check_interval"]
    )
    retry_check_interval: int | None = Field(
        None, ge=1, description=DESCRIPTION["retry_check_interval"]
    )
    active_check_enabled: Enablement | None = Field(
        None, description=DESCRIPTION["active_check_enabled"]
    )
    passive_check_enabled: Enablement | None = Field(
        None, description=DESCRIPTION["passive_check_enabled"]
    )


class HostNotifications(BaseModel):
    model_config = ConfigDict(extra="forbid")

    enabled: Enablement | None = Field(None, description=DESCRIPTION["enabled"])
    contact_additive_inheritance: bool | None = Field(
        None, description=DESCRIPTION["contact_additive_inheritance"]
    )
    contact_group_additive_inheritance: bool | None = Field(
        None, description=DESCRIPTION["contact_group_additive_inheritance"]
    )
    first_delay: int | None = Field(None, ge=0, description=DESCRIPTION["first_delay"])
    recovery_delay: int | None = Field(None, ge=0, description=DESCRIPTION["recovery_delay"])


class HostDataProcessing(BaseModel):
    model_config = ConfigDict(extra="forbid")

    acknowledgment_timeout: int | None = Field(
        None, gt=0, description=DESCRIPTION["acknowledgment_timeout"]
    )
    check_freshness: Enablement | None = Field(None, description=DESCRIPTION["check_freshness"])
    freshness_threshold: int | None = Field(
        None, ge=0, description=DESCRIPTION["freshness_threshold"]
    )
    flap_detection_enabled: Enablement | None = Field(
        None, description=DESCRIPTION["flap_detection_enabled"]
    )
    low_flap_threshold: int | None = Field(
        None, ge=0, le=100, description=DESCRIPTION["low_flap_threshold"]
    )
    high_flap_threshold: int | None = Field(
        None, ge=0, le=100, description=DESCRIPTION["high_flap_threshold"]
    )
    event_handler_command_id: int | None = Field(
        None, description=DESCRIPTION["event_handler_command_id"]
    )
    event_handler_args: list[str] | None = Field(
        None, description=DESCRIPTION["event_handler_args"]
    )


class HostBaseParams(BaseParams):
    model_type: Literal["host"] = "host"

    alias: str | None = Field(None, description=DESCRIPTION["alias"])
    snmp_community: str | None = Field(None, description=DESCRIPTION["snmp_community"])
    snmp_version: Literal["1", "2c", "3"] | None = Field(
        None, description=DESCRIPTION["snmp_version"]
    )
    severity_id: int | None = Field(None, description=DESCRIPTION["severity_id"])
    host_group_ids: list[int] | None = Field(None, description=DESCRIPTION["host_group_ids"])
    category_ids: list[int] | None = Field(None, description=DESCRIPTION["category_ids"])
    template_ids: list[int] | None = Field(None, description=DESCRIPTION["template_ids"])
    extended_informations: HostExtendedInformations | None = Field(
        None, description=DESCRIPTION["extended_informations"]
    )
    scheduling_options: HostSchedulingOptions | None = Field(
        None, description=DESCRIPTION["scheduling_options"]
    )
    notifications: HostNotifications | None = Field(None, description=DESCRIPTION["notifications"])
    data_processing: HostDataProcessing | None = Field(
        None, description=DESCRIPTION["data_processing"]
    )


class HostFullParams(HostBaseParams):
    poller_id: int = Field(description=DESCRIPTION["poller_id"])
    name: str = Field(description=DESCRIPTION["name"])
    address: str = Field(description=DESCRIPTION["address"])
    check_options: HostCheckOptions | None = Field(None, description=DESCRIPTION["check_options"])


class HostPartialParams(HostBaseParams):
    poller_id: int | None = Field(None, description=DESCRIPTION["poller_id"])
    name: str | None = Field(None, description=DESCRIPTION["name"])
    address: str | None = Field(None, description=DESCRIPTION["address"])
    activated: bool | None = Field(None, description=DESCRIPTION["activated"])
    check_options: HostCheckOptionsUpdate | None = Field(
        None, description=DESCRIPTION["check_options"]
    )


class HostView(BaseView):
    id: int
    name: str
    alias: str | None = None
    address: str
    poller: Link
    templates: list[Link]
    activated: bool


class Host(
    CreateMixin[HostFullParams],
    PatchMixin[HostPartialParams],
    DeleteMixin,
    ListMixin[HostFilter, HostOrder, HostView],
):
    """
    Client of the Centreon API Platform `configuration/hosts` endpoint.
    """

    endpoint: ClassVar[str] = "api/configuration/hosts"

    model_type: ClassVar[str] = "host"

    view_cls: ClassVar[type[HostView]] = HostView
    order_cls: ClassVar[type[HostOrder]] = HostOrder
    filter_cls: ClassVar[type[HostFilter]] = HostFilter
    full_params_cls: ClassVar[type[HostFullParams]] = HostFullParams
    partial_params_cls: ClassVar[type[HostPartialParams]] = HostPartialParams
