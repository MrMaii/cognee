from types import SimpleNamespace

import pytest

from cognee.api.v1.health.health import HealthChecker, HealthStatus


@pytest.mark.asyncio
async def test_file_storage_health_check_preserves_existing_probe_name(monkeypatch, tmp_path):
    existing_file = tmp_path / "health_check_test"
    existing_file.write_text("keep me", encoding="utf-8")

    monkeypatch.setattr(
        "cognee.base_config.get_base_config",
        lambda: SimpleNamespace(data_root_directory=str(tmp_path)),
    )

    result = await HealthChecker().check_file_storage()

    assert result.status is HealthStatus.HEALTHY
    assert existing_file.read_text(encoding="utf-8") == "keep me"
    assert list(tmp_path.iterdir()) == [existing_file]
