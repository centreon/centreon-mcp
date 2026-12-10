from collections.abc import Sequence
from unittest.mock import AsyncMock, patch

import pytest

from centreon_mcp.utils.base import BaseFilter, Page, PageMetadata
from centreon_mcp.utils.mixins.v26_10 import ListMixin

# Unchanged from 25.10, as the mixins they test
from .v25_10 import TestCreateMixinBase, TestDeleteMixinBase
from .v25_10 import TestPatchMixinBase as TestPatchMixinBaseV25_10

__all__ = [
    "TestCreateMixinBase",
    "TestDeleteMixinBase",
    "TestListMixinBase",
    "TestPatchMixinBase",
]

MODULE = "centreon_mcp.utils.mixins.v26_10"


class TestPatchMixinBase(TestPatchMixinBaseV25_10):
    __test__ = False

    content_type = "application/merge-patch+json"


class TestListMixinBase:
    __test__ = False

    @patch(f"{MODULE}.request", new_callable=AsyncMock)
    async def test_list(
        self,
        request: AsyncMock,
        model: type[ListMixin],
        filters: Sequence[BaseFilter],
        params: dict,
        endpoint: str,
        payload: dict,
    ):

        # Setup args
        limit = 10
        page = 1

        # Mock request: a JSON-LD collection
        request.return_value = {"totalItems": 50, "member": [payload]}

        # Call test function
        result = await model.list(filters, limit, page)

        # Assert the filter is sent as query parameters, asking for JSON-LD
        params = params | {"page": page, "itemsPerPage": limit}
        request.assert_awaited_once_with(
            "GET", endpoint, params=params, accept="application/ld+json"
        )

        # Assert result
        assert result == Page(
            results=[model.view_cls(**payload)], meta=PageMetadata(page=page, limit=limit, total=50)
        )

    @patch(f"{MODULE}.request", new_callable=AsyncMock)
    async def test_list_without_filters(
        self,
        request: AsyncMock,
        model: type[ListMixin],
        filters: Sequence[BaseFilter],
        params: dict,
        endpoint: str,
        payload: dict,
    ):

        # Mock request: an empty JSON-LD collection
        request.return_value = {"totalItems": 0, "member": []}

        # Call test function
        result = await model.list()

        # Assert only the paging parameters are sent, and the API defaults reported
        params = {"page": None, "itemsPerPage": None}
        request.assert_awaited_once_with(
            "GET", endpoint, params=params, accept="application/ld+json"
        )
        assert result == Page(results=[], meta=PageMetadata(page=1, limit=30, total=0))

    @pytest.mark.parametrize("several_filters,ordered", [(True, False), (False, True)])
    @patch(f"{MODULE}.request", new_callable=AsyncMock)
    async def test_list_refused(
        self,
        request: AsyncMock,
        several_filters: bool,
        ordered: bool,
        model: type[ListMixin],
        filters: Sequence[BaseFilter],
        params: dict,
        endpoint: str,
        payload: dict,
    ):

        # Assert several filters or an order are refused before any request
        with pytest.raises(ValueError):
            await model.list(
                [*filters, *filters] if several_filters else filters,
                order=model.order_cls() if ordered else None,
            )
        request.assert_not_awaited()
