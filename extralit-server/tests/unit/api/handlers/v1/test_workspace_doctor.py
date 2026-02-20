import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient
from extralit_server.models import UserRole
from tests.factories import WorkspaceFactory, UserFactory, DatasetFactory
from extralit_server.constants import API_KEY_HEADER_NAME

@pytest.mark.asyncio
class TestWorkspaceDoctor:
    async def test_workspace_doctor_indexes_check(self, async_client: AsyncClient):
        workspace = await WorkspaceFactory.create(name="test-workspace-doctor")
        owner = await UserFactory.create(role=UserRole.owner, workspaces=[workspace])

        # Create datasets
        d1 = await DatasetFactory.create(workspace=workspace, name="dataset1")
        d2 = await DatasetFactory.create(workspace=workspace, name="dataset2")
        d3 = await DatasetFactory.create(workspace=workspace, name="dataset3")

        # Mock dependencies
        with patch("extralit_server.contexts.files.bucket_exists", new_callable=AsyncMock) as mock_bucket_exists, \
             patch("extralit_server.contexts.files.get_bucket_versioning", new_callable=AsyncMock) as mock_versioning, \
             patch("extralit_server.api.handlers.v1.workspaces.get_search_engine") as mock_get_search_engine:

            mock_bucket_exists.return_value = True
            mock_versioning.return_value = {"status": "Enabled"}

            # Setup search engine mock
            mock_engine = AsyncMock()

            async def index_exists_side_effect(index_name):
                if index_name == f"ex.{d2.id}":
                    return False
                return True

            mock_engine._index_exists_request.side_effect = index_exists_side_effect

            # Mock the context manager behavior that the code EXPECTS
            mock_ctx = AsyncMock()
            mock_ctx.__aenter__.return_value = mock_engine
            mock_ctx.__aexit__.return_value = None

            mock_get_search_engine.return_value = mock_ctx

            # Execute
            response = await async_client.post(
                f"/api/v1/workspaces/{workspace.id}/doctor",
                headers={API_KEY_HEADER_NAME: owner.api_key}
            )

            assert response.status_code == 200
            data = response.json()

            es_check = next((c for c in data["checks"] if c["check_name"] == "elasticsearch_indexes"), None)
            assert es_check is not None
            assert es_check["status"] == "warning"
            assert "dataset2" in es_check["message"]
            assert "dataset1" not in es_check["message"]
            assert "dataset3" not in es_check["message"]

            # Verify calls
            assert mock_engine._index_exists_request.call_count == 3
