from datetime import UTC, datetime

import pytest
from utils.mixins.v25_10 import TestDeleteMixinBase, TestListMixinBase, TestSetMixinBase

from centreon_mcp.types.monitoring.actions.acknowledgement import (
    Acknowledgement,
    AcknowledgementFilter,
    AcknowledgementOrder,
    AcknowledgementParams,
)
from centreon_mcp.types.monitoring.actions.check import Check, CheckParams
from centreon_mcp.types.monitoring.actions.downtime import (
    Downtime,
    DowntimeFilter,
    DowntimeOrder,
    DowntimeParams,
)


@pytest.mark.parametrize(
    "model,endpoint",
    [
        (Downtime, "api/latest/monitoring/downtimes"),
    ],
)
class TestDeleteMixin(TestDeleteMixinBase):
    __test__ = True


@pytest.mark.parametrize(
    "model,filters,order,search,sort_by,endpoint,payload",
    [
        (
            Acknowledgement,
            [AcknowledgementFilter()],
            AcknowledgementOrder(order="ASC", field="host.state"),
            '{"$or": []}',
            '{"host.state": "ASC"}',
            "api/latest/monitoring/acknowledgements",
            {
                "id": 10,
                "host_id": 10,
                "service_id": 10,
                "author_id": 10,
                "author_name": "author_name",
                "comment": "comment",
                "deletion_time": "2026-05-28T10:00:00",
                "entry_time": "2026-05-28T10:00:00",
                "is_notify_contacts": True,
                "is_persistent_comment": True,
                "is_sticky": True,
                "type": 1,
            },
        ),
        (
            Downtime,
            [DowntimeFilter(host_name="host_name", is_fixed=True)],
            DowntimeOrder(order="DESC", field="start_time"),
            '{"$or": [{"$and": [{"host.name": {"$lk": "host_name"}}, {"is_fixed": {"$eq": true}}]}]}',
            '{"start_time": "DESC"}',
            "api/latest/monitoring/downtimes",
            {
                "id": 10,
                "author_id": 10,
                "author_name": "author_name",
                "host_id": 10,
                "poller_id": 10,
                "comment": "comment",
                "is_started": True,
                "is_fixed": True,
                "is_cancelled": False,
            },
        ),
    ],
)
class TestListMixin(TestListMixinBase):
    __test__ = True


@pytest.mark.parametrize(
    "model,params,endpoint,payload",
    [
        (
            Acknowledgement,
            AcknowledgementParams(comment="comment"),
            "api/latest/monitoring/resources/acknowledge",
            {
                "acknowledgement": {
                    "comment": "comment",
                    "with_services": True,
                    "is_notify_contacts": True,
                    "is_persistent_comment": True,
                    "is_sticky": True,
                    "force_active_checks": True,
                },
            },
        ),
        (
            Downtime,
            DowntimeParams(
                start_time=datetime(2026, 7, 21, tzinfo=UTC),
                end_time=datetime(2026, 7, 21, tzinfo=UTC),
                is_fixed=True,
                duration=3600,
                comment="comment",
                with_services=True,
            ),
            "api/latest/monitoring/resources/downtime",
            {
                "downtime": {
                    "start_time": "2026-07-21T00:00:00Z",
                    "end_time": "2026-07-21T00:00:00Z",
                    "is_fixed": True,
                    "duration": 3600,
                    "comment": "comment",
                    "with_services": True,
                },
            },
        ),
        (
            Check,
            CheckParams(is_forced=True),
            "api/latest/monitoring/resources/check",
            {
                "check": {"is_forced": True},
            },
        ),
    ],
)
class TestSetMixin(TestSetMixinBase):
    __test__ = True
