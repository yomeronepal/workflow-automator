from __future__ import annotations

import json
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from db.database import Base


def _utcnow() -> datetime:
    """Return the current UTC timestamp."""
    return datetime.now(timezone.utc)


def _new_id() -> str:
    """Generate a new UUID string."""
    return str(uuid4())


class WorkflowRow(Base):
    """SQLAlchemy model for persisting workflows.

    Stores nodes and edges as serialized JSON text columns
    for simplicity. Each workflow has a unique ID, name, and
    timestamps.
    """

    __tablename__ = "workflows"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_id
    )
    name: Mapped[str] = mapped_column(String(255), default="Untitled Workflow")
    nodes_json: Mapped[str] = mapped_column(Text, default="[]")
    edges_json: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    def get_nodes(self) -> list[dict]:
        """Deserialize the nodes JSON column.

        Returns:
            List of node definition dictionaries.
        """
        return json.loads(self.nodes_json)

    def set_nodes(self, nodes: list[dict]) -> None:
        """Serialize and store node definitions as JSON.

        Args:
            nodes: List of node definition dictionaries.
        """
        self.nodes_json = json.dumps(nodes)

    def get_edges(self) -> list[dict]:
        """Deserialize the edges JSON column.

        Returns:
            List of edge definition dictionaries.
        """
        return json.loads(self.edges_json)

    def set_edges(self, edges: list[dict]) -> None:
        """Serialize and store edge definitions as JSON.

        Args:
            edges: List of edge definition dictionaries.
        """
        self.edges_json = json.dumps(edges)


class RunRow(Base):
    """SQLAlchemy model for persisting workflow run results.

    Stores per-node results as a serialized JSON text column.
    """

    __tablename__ = "runs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=_new_id
    )
    workflow_id: Mapped[str] = mapped_column(String(36), index=True)
    status: Mapped[str] = mapped_column(String(20), default="success")
    node_results_json: Mapped[str] = mapped_column(Text, default="[]")
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )

    def get_node_results(self) -> list[dict]:
        """Deserialize the node results JSON column.

        Returns:
            List of node execution result dictionaries.
        """
        return json.loads(self.node_results_json)

    def set_node_results(self, results: list[dict]) -> None:
        """Serialize and store node execution results as JSON.

        Args:
            results: List of node execution result dicts.
        """
        self.node_results_json = json.dumps(results)
