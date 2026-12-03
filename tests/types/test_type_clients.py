import pytest

from centreon_mcp.types.configuration import (
    command,
    host,
    host_category,
    host_group,
    host_severity,
    host_template,
    monitoring_server,
    service,
    service_category,
    service_group,
    service_severity,
    service_template,
    time_period,
)
from centreon_mcp.types.configuration import mapping as configuration_mapping
from centreon_mcp.types.monitoring import host_group as monitoring_host_group
from centreon_mcp.types.monitoring import mapping as monitoring_mapping
from centreon_mcp.types.monitoring import monitoring_server as monitoring_monitoring_server
from centreon_mcp.types.monitoring import resource, servicegroup
from centreon_mcp.types.monitoring.actions import acknowledgement, downtime
from centreon_mcp.types.monitoring.status import host as host_status
from centreon_mcp.types.monitoring.status import service as service_status
from centreon_mcp.utils.base import BaseView


@pytest.mark.parametrize(
    "client,view",
    [
        (command.Command, command.CommandView),
        (host.Host, host.HostView),
        (host_category.HostCategory, host_category.HostCategoryView),
        (host_group.HostGroup, host_group.HostGroupView),
        (host_severity.HostSeverity, host_severity.HostSeverityView),
        (host_template.HostTemplate, host_template.HostTemplateView),
        (monitoring_server.MonitoringServer, monitoring_server.MonitoringServerView),
        (service.Service, service.ServiceView),
        (service_category.ServiceCategory, service_category.ServiceCategoryView),
        (service_group.ServiceGroup, service_group.ServiceGroupView),
        (service_severity.ServiceSeverity, service_severity.ServiceSeverityView),
        (service_template.ServiceTemplate, service_template.ServiceTemplateView),
        (time_period.TimePeriod, time_period.TimePeriodView),
        (monitoring_host_group.HostGroup, monitoring_host_group.HostGroupView),
        (servicegroup.ServiceGroup, servicegroup.ServiceGroupView),
        (
            monitoring_monitoring_server.MonitoringServer,
            monitoring_monitoring_server.MonitoringServerView,
        ),
        (resource.Resource, resource.ResourceView),
        (acknowledgement.Acknowledgement, acknowledgement.AcknowledgementView),
        (downtime.Downtime, downtime.DowntimeView),
        (host_status.HostStatusCount, host_status.HostStatusCountView),
        (service_status.ServiceStatusCount, service_status.ServiceStatusCountView),
    ],
)
def test_client_view_cls(client: type, view: type):
    # Configuration and monitoring declare views with the same name: compare identities.
    assert client.view_cls is view


@pytest.mark.parametrize(
    "mapping,package",
    [
        (configuration_mapping, "centreon_mcp.types.configuration."),
        (monitoring_mapping, "centreon_mcp.types.monitoring."),
    ],
)
def test_mapping_clients_package(mapping, package: str):
    dicts = [value for name, value in vars(mapping).items() if name.startswith("MODELS_MIXIN_")]
    assert dicts
    for clients in dicts:
        for model_type, client in clients.items():
            assert client.__module__.startswith(package), (model_type, client)
            assert not issubclass(client, BaseView), (model_type, client)
