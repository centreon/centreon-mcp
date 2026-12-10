import pytest
from utils.mixins.v25_10 import TestCountMixinBase

from centreon_mcp.types.monitoring.status.host import HostStatusCount, HostStatusCountFilter
from centreon_mcp.types.monitoring.status.service import (
    ServiceStatusCount,
    ServiceStatusCountFilter,
)


@pytest.mark.parametrize(
    "model,filters,search,endpoint,payload",
    [
        (
            HostStatusCount,
            [HostStatusCountFilter(host_group_name="host_group_name")],
            '{"$or": [{"$and": [{"host_group.name": {"$lk": "host_group_name"}}]}]}',
            "api/latest/monitoring/hosts/status",
            {
                "total": 10,
                "pending": {"total": 1},
                "down": {"total": 2},
                "up": {"total": 5},
                "unreachable": {"total": 2},
            },
        ),
        (
            ServiceStatusCount,
            [ServiceStatusCountFilter(service_category_name="service_category_name")],
            '{"$or": [{"$and": [{"service_category.name": {"$lk": "service_category_name"}}]}]}',
            "api/latest/monitoring/services/status",
            {
                "total": 10,
                "pending": {"total": 1},
                "unknown": {"total": 1},
                "critical": {"total": 1},
                "warning": {"total": 2},
                "ok": {"total": 5},
            },
        ),
    ],
)
class TestCountMixin(TestCountMixinBase):
    __test__ = True
