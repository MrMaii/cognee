from unittest.mock import AsyncMock

import pytest

pytest.importorskip("neo4j")

from cognee.infrastructure.databases.graph.neo4j_driver.adapter import Neo4jAdapter


@pytest.mark.asyncio
async def test_filtered_graph_edges_fall_back_to_returned_endpoint_ids():
    adapter = Neo4jAdapter(
        "bolt://unused",
        graph_database_allow_anonymous=True,
        driver=object(),
    )
    adapter.query = AsyncMock(
        side_effect=[
            [
                {"id": "source", "properties": {"id": "source", "type": "CodeSymbol"}},
                {"id": "target", "properties": {"id": "target", "type": "CodeSymbol"}},
            ],
            [
                {
                    "source": "source",
                    "target": "target",
                    "type": "calls",
                    "properties": {},
                }
            ],
        ]
    )

    _nodes, edges = await adapter.get_filtered_graph_data([{"type": ["CodeSymbol"]}])

    assert edges == [("source", "target", "calls", {})]
    edge_query = adapter.query.await_args_list[1].args[0]
    assert "m.id AS target" in edge_query


@pytest.mark.asyncio
async def test_filtered_graph_data_binds_values_for_nodes_and_edges():
    adapter = Neo4jAdapter(
        "bolt://unused",
        graph_database_allow_anonymous=True,
        driver=object(),
    )
    adapter.query = AsyncMock(side_effect=[[], []])

    values = ["CodeSymbol", "Section n.1", "it's quoted"]
    await adapter.get_filtered_graph_data([{"type": values}])

    node_query, node_params = adapter.query.await_args_list[0].args
    edge_query, edge_params = adapter.query.await_args_list[1].args
    assert node_params == {"filter_0": values}
    assert edge_params == node_params
    assert "$filter_0" in node_query
    assert "`type`" in node_query
    assert "it's quoted" not in node_query
    assert "n.`type`" in edge_query
    assert "m.`type`" in edge_query
