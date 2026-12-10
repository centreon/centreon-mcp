import pytest
from utils.mixins.v25_10 import TestListMixinBase

from centreon_mcp.types.monitoring.host_group import HostGroup, HostGroupFilter, HostGroupOrder
from centreon_mcp.types.monitoring.monitoring_server import (
    MonitoringServer,
    MonitoringServerFilter,
    MonitoringServerOrder,
)
from centreon_mcp.types.monitoring.resource import Resource, ResourceFilter, ResourceOrder
from centreon_mcp.types.monitoring.servicegroup import (
    ServiceGroup,
    ServiceGroupFilter,
    ServiceGroupOrder,
)


@pytest.mark.parametrize(
    "model,filters,order,search,sort_by,endpoint,payload",
    [
        (
            MonitoringServer,
            [MonitoringServerFilter(monitoring_server_id=10, monitoring_server_name="poller_name")],
            MonitoringServerOrder(order="ASC", field="name"),
            '{"$or": [{"$and": [{"id": {"$eq": 10}}, {"name": {"$lk": "poller_name"}}]}]}',
            '{"name": "ASC"}',
            "api/latest/monitoring/servers",
            {"id": 10, "name": "monitoring_server_name", "is_running": True},
        ),
        (
            HostGroup,
            [HostGroupFilter(poller_id=10, host_address="host_address")],
            HostGroupOrder(order="ASC", field="host.state"),
            '{"$or": [{"$and": [{"host.address": {"$lk": "host_address"}}, {"poller.id": {"$eq": 10}}]}]}',
            '{"host.state": "ASC"}',
            "api/latest/monitoring/hostgroups",
            {
                "id": 10,
                "name": "HOST_group_name",
            },
        ),
        (
            ServiceGroup,
            [ServiceGroupFilter(poller_id=10, host_address="host_address")],
            ServiceGroupOrder(order="ASC", field="host.state"),
            '{"$or": [{"$and": [{"host.address": {"$lk": "host_address"}}, {"poller.id": {"$eq": 10}}]}]}',
            '{"host.state": "ASC"}',
            "api/latest/monitoring/servicegroups",
            {
                "id": 10,
                "name": "service_group_name",
            },
        ),
        (
            Resource,
            [ResourceFilter(resource_parent_name="parent_name", information_like="info_like")],
            ResourceOrder(order="DESC", field="host.address"),
            '{"$or": [{"$and": [{"parent_name": {"$lk": "parent_name"}}, {"information": {"$lk": "info_like"}}]}]}',
            '{"host.address": "DESC"}',
            "api/latest/monitoring/resources",
            {
                "id": 10,
                "uuid": "resource_uuid",
                "type": "service",
                "name": "resource_name",
                "host_id": 10,
                "monitoring_server_name": "poller_name",
                "parent": {"id": 20, "name": "host_name", "type": "host"},
                "is_in_downtime": False,
                "is_acknowledged": False,
                "is_in_flapping": False,
                "status": {"code": 0, "severity_code": 0, "name": "UP"},
                "has_active_checks_enabled": False,
                "has_passive_checks_enabled": False,
            },
        ),
    ],
)
class TestListMixin(TestListMixinBase):
    __test__ = True
