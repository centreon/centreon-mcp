from typing import Annotated

from pydantic import Field

from centreon_mcp.types.configuration.command import (
    CommandFilter,
    CommandOrder,
    CommandParams,
    CommandView,
)
from centreon_mcp.types.configuration.host import (
    HostFilter,
    HostFullParams,
    HostOrder,
    HostPartialParams,
    HostView,
)
from centreon_mcp.types.configuration.host_category import (
    HostCategoryFilter,
    HostCategoryFullParams,
    HostCategoryOrder,
    HostCategoryPartialParams,
    HostCategoryView,
)
from centreon_mcp.types.configuration.host_group import (
    HostGroupFilter,
    HostGroupFullParams,
    HostGroupOrder,
    HostGroupPartialParams,
    HostGroupView,
)
from centreon_mcp.types.configuration.host_severity import (
    HostSeverityFilter,
    HostSeverityFullParams,
    HostSeverityOrder,
    HostSeverityPartialParams,
    HostSeverityView,
)
from centreon_mcp.types.configuration.host_template import (
    HostTemplateFilter,
    HostTemplateFullParams,
    HostTemplateOrder,
    HostTemplatePartialParams,
    HostTemplateView,
)
from centreon_mcp.types.configuration.monitoring_server import (
    MonitoringServerFilter,
    MonitoringServerOrder,
    MonitoringServerView,
)
from centreon_mcp.types.configuration.service import (
    ServiceFilter,
    ServiceFullParams,
    ServiceOrder,
    ServicePartialParams,
    ServiceView,
)
from centreon_mcp.types.configuration.service_category import (
    ServiceCategoryFilter,
    ServiceCategoryFullParams,
    ServiceCategoryOrder,
    ServiceCategoryView,
)
from centreon_mcp.types.configuration.service_group import (
    ServiceGroupFilter,
    ServiceGroupFullParams,
    ServiceGroupOrder,
    ServiceGroupView,
)
from centreon_mcp.types.configuration.service_severity import (
    ServiceSeverityFilter,
    ServiceSeverityFullParams,
    ServiceSeverityOrder,
    ServiceSeverityPartialParams,
    ServiceSeverityView,
)
from centreon_mcp.types.configuration.service_template import (
    ServiceTemplateFilter,
    ServiceTemplateFullParams,
    ServiceTemplateOrder,
    ServiceTemplatePartialParams,
    ServiceTemplateView,
)
from centreon_mcp.types.configuration.time_period import (
    TimePeriodFilter,
    TimePeriodFullParams,
    TimePeriodOrder,
    TimePeriodPartialParams,
    TimePeriodView,
)

ConfigurationFilter = Annotated[
    CommandFilter
    | HostCategoryFilter
    | HostGroupFilter
    | HostSeverityFilter
    | HostTemplateFilter
    | HostFilter
    | ServiceFilter
    | ServiceCategoryFilter
    | ServiceGroupFilter
    | ServiceTemplateFilter
    | ServiceSeverityFilter
    | MonitoringServerFilter
    | TimePeriodFilter,
    Field(discriminator="model_type"),
]

ConfigurationOrder = Annotated[
    CommandOrder
    | HostCategoryOrder
    | HostGroupOrder
    | HostSeverityOrder
    | HostTemplateOrder
    | HostOrder
    | ServiceOrder
    | ServiceCategoryOrder
    | ServiceGroupOrder
    | ServiceTemplateOrder
    | ServiceSeverityOrder
    | MonitoringServerOrder
    | TimePeriodOrder,
    Field(discriminator="model_type"),
]

ConfigurationFullParams = Annotated[
    HostCategoryFullParams
    | HostGroupFullParams
    | HostSeverityFullParams
    | HostTemplateFullParams
    | HostFullParams
    | ServiceFullParams
    | ServiceCategoryFullParams
    | ServiceGroupFullParams
    | ServiceTemplateFullParams
    | ServiceSeverityFullParams
    | CommandParams
    | TimePeriodFullParams,
    Field(discriminator="model_type"),
]

ConfigurationPartialParams = Annotated[
    HostCategoryPartialParams
    | HostGroupPartialParams
    | HostSeverityPartialParams
    | HostTemplatePartialParams
    | HostPartialParams
    | ServicePartialParams
    | ServiceTemplatePartialParams
    | ServiceSeverityPartialParams
    | TimePeriodPartialParams,
    Field(discriminator="model_type"),
]

Configuration = (
    CommandView
    | HostCategoryView
    | HostGroupView
    | HostSeverityView
    | HostTemplateView
    | HostView
    | MonitoringServerView
    | ServiceView
    | ServiceCategoryView
    | ServiceGroupView
    | ServiceTemplateView
    | ServiceSeverityView
    | TimePeriodView
)
