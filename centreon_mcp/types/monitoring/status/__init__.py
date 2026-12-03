from typing import Annotated

from pydantic import Field

from centreon_mcp.types.monitoring.status.host import HostStatusCountFilter, HostStatusCountView
from centreon_mcp.types.monitoring.status.service import (
    ServiceStatusCountFilter,
    ServiceStatusCountView,
)

ResourceStatusCountFilter = Annotated[
    HostStatusCountFilter | ServiceStatusCountFilter,
    Field(discriminator="model_type"),
]


ResourceStatusCount = HostStatusCountView | ServiceStatusCountView
