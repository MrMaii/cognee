import pytest

from cognee.modules.pipelines.operations.run_parallel import run_tasks_parallel
from cognee.modules.pipelines.tasks.task import Task


@pytest.mark.asyncio
async def test_run_tasks_parallel_returns_single_task_result():
    async def process(value):
        return f"processed: {value}"

    parallel = run_tasks_parallel([Task(process)])

    assert await parallel.run("input") == "processed: input"


@pytest.mark.asyncio
async def test_run_tasks_parallel_returns_empty_for_no_tasks():
    parallel = run_tasks_parallel([])

    assert await parallel.run("input") == []
