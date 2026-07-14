"""Neo4j knowledge graph v1 — service dependencies and incident patterns."""

from __future__ import annotations

import logging
from typing import Any
from uuid import uuid4

from neo4j import AsyncGraphDatabase, AsyncDriver

from api_gateway.config import settings
from api_gateway.schemas.knowledge_graph import GraphEdge, GraphNode, KnowledgeGraphResponse

logger = logging.getLogger(__name__)

CONSTRAINTS = [
    "CREATE CONSTRAINT service_name IF NOT EXISTS FOR (s:Service) REQUIRE s.name IS UNIQUE",
    "CREATE CONSTRAINT incident_id IF NOT EXISTS FOR (i:Incident) REQUIRE i.id IS UNIQUE",
    "CREATE CONSTRAINT runbook_name IF NOT EXISTS FOR (r:Runbook) REQUIRE r.name IS UNIQUE",
    "CREATE CONSTRAINT deployment_id IF NOT EXISTS FOR (d:Deployment) REQUIRE d.id IS UNIQUE",
    "CREATE CONSTRAINT agent_name IF NOT EXISTS FOR (a:Agent) REQUIRE a.name IS UNIQUE",
    "CREATE CONSTRAINT infra_name IF NOT EXISTS FOR (n:Infrastructure) REQUIRE n.name IS UNIQUE",
]


class KnowledgeGraphService:
    """Per-tenant knowledge graph backed by Neo4j."""

    def __init__(self) -> None:
        self._driver: AsyncDriver | None = None

    @property
    def enabled(self) -> bool:
        return settings.neo4j_enabled

    async def connect(self) -> None:
        if not self.enabled:
            return
        if self._driver is None:
            self._driver = AsyncGraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password),
            )
            await self._ensure_schema()

    async def close(self) -> None:
        if self._driver:
            await self._driver.close()
            self._driver = None

    async def _ensure_schema(self) -> None:
        assert self._driver is not None
        async with self._driver.session() as session:
            for stmt in CONSTRAINTS:
                await session.run(stmt)

    async def get_graph(self, *, environment: str | None = None) -> KnowledgeGraphResponse:
        if not self.enabled:
            return self._demo_fallback()

        try:
            await self.connect()
        except Exception as exc:
            logger.warning("Knowledge graph connect failed: %s", exc)
            return self._demo_fallback()

        assert self._driver is not None

        params: dict[str, Any] = {}
        if environment:
            node_query = """
                MATCH (n)
                WHERE (n:Service OR n:Incident OR n:Runbook OR n:Deployment OR n:Infrastructure)
                  AND coalesce(n.environment, 'staging') = $environment
                RETURN n, labels(n) AS labels
            """
            params["environment"] = environment
        else:
            node_query = """
                MATCH (n)
                WHERE n:Service OR n:Incident OR n:Runbook OR n:Deployment OR n:Infrastructure
                RETURN n, labels(n) AS labels
            """

        async with self._driver.session() as session:
            node_result = await session.run(node_query, params)

            nodes: list[GraphNode] = []
            async for record in node_result:
                node = record["n"]
                labels = record["labels"]
                node_type = next(
                    (lb for lb in labels if lb != "Entity"),
                    labels[0] if labels else "Unknown",
                )
                props = dict(node)
                node_id = props.pop("id", None) or props.get("name") or str(uuid4())
                nodes.append(
                    GraphNode(
                        id=str(node_id),
                        label=props.get("name") or props.get("title") or str(node_id),
                        type=node_type,
                        properties=props,
                    )
                )

            edge_result = await session.run(
                """
                MATCH (a)-[r]->(b)
                WHERE (a:Service OR a:Incident OR a:Runbook OR a:Deployment OR a:Infrastructure)
                  AND (b:Service OR b:Incident OR b:Runbook OR b:Deployment OR b:Infrastructure)
                RETURN a, type(r) AS rel_type, b, r
                LIMIT 500
                """
            )
            edges: list[GraphEdge] = []
            async for record in edge_result:
                source = record["a"]
                target = record["b"]
                rel = record["rel_type"]
                source_id = source.get("id") or source.get("name")
                target_id = target.get("id") or target.get("name")
                edges.append(
                    GraphEdge(
                        id=f"{source_id}-{rel}-{target_id}",
                        source=str(source_id),
                        target=str(target_id),
                        type=rel,
                        properties=dict(record["r"]) if record["r"] else {},
                    )
                )

        stats = {
            "services": sum(1 for n in nodes if n.type == "Service"),
            "incidents": sum(1 for n in nodes if n.type == "Incident"),
            "runbooks": sum(1 for n in nodes if n.type == "Runbook"),
            "deployments": sum(1 for n in nodes if n.type == "Deployment"),
            "edges": len(edges),
        }
        if not nodes:
            return await self.seed_demo(environment=environment or "staging")
        return KnowledgeGraphResponse(nodes=nodes, edges=edges, stats=stats)

    async def add_dependency(
        self, *, source: str, target: str, environment: str = "staging"
    ) -> None:
        await self.connect()
        if not self._driver:
            return
        async with self._driver.session() as session:
            await session.run(
                """
                MERGE (s:Service {name: $source})
                SET s.environment = $environment
                MERGE (t:Service {name: $target})
                SET t.environment = $environment
                MERGE (s)-[:DEPENDS_ON]->(t)
                """,
                source=source,
                target=target,
                environment=environment,
            )

    async def record_incident(
        self,
        *,
        title: str,
        service: str,
        severity: str = "warning",
        runbook: str | None = None,
        environment: str = "staging",
    ) -> str:
        incident_id = str(uuid4())
        await self.connect()
        if not self._driver:
            return incident_id
        async with self._driver.session() as session:
            await session.run(
                """
                MERGE (svc:Service {name: $service})
                SET svc.environment = $environment
                CREATE (inc:Incident {
                    id: $incident_id,
                    title: $title,
                    severity: $severity,
                    environment: $environment
                })
                MERGE (inc)-[:AFFECTS]->(svc)
                """,
                incident_id=incident_id,
                title=title,
                service=service,
                severity=severity,
                environment=environment,
            )
            if runbook:
                await session.run(
                    """
                    MATCH (inc:Incident {id: $incident_id})
                    MERGE (rb:Runbook {name: $runbook})
                    MERGE (inc)-[:RESOLVED_BY]->(rb)
                    """,
                    incident_id=incident_id,
                    runbook=runbook,
                )
        return incident_id

    async def record_deployment(
        self,
        *,
        service: str,
        pipeline: str,
        status: str,
        environment: str = "staging",
    ) -> str:
        deployment_id = str(uuid4())
        await self.connect()
        if not self._driver:
            return deployment_id
        async with self._driver.session() as session:
            await session.run(
                """
                MERGE (svc:Service {name: $service})
                SET svc.environment = $environment
                CREATE (dep:Deployment {
                    id: $deployment_id,
                    pipeline: $pipeline,
                    status: $status,
                    environment: $environment
                })
                MERGE (dep)-[:TARGETS]->(svc)
                """,
                deployment_id=deployment_id,
                service=service,
                pipeline=pipeline,
                status=status,
                environment=environment,
            )
        return deployment_id

    async def record_agent_action(
        self,
        *,
        agent_name: str,
        agent_type: str,
        service: str,
        outcome: str,
        environment: str = "staging",
    ) -> None:
        await self.connect()
        if not self._driver:
            return
        async with self._driver.session() as session:
            await session.run(
                """
                MERGE (svc:Service {name: $service})
                SET svc.environment = $environment
                MERGE (agent:Agent {name: $agent_name})
                SET agent.type = $agent_type
                CREATE (action:AgentAction {
                    id: randomUUID(),
                    outcome: $outcome,
                    environment: $environment
                })
                MERGE (action)-[:PERFORMED_ON]->(svc)
                MERGE (action)-[:EXECUTED_BY]->(agent)
                """,
                agent_name=agent_name,
                agent_type=agent_type,
                service=service,
                outcome=outcome,
                environment=environment,
            )

    async def seed_demo(self, *, environment: str = "staging") -> KnowledgeGraphResponse:
        """Populate demo service map and incident patterns for POC walkthroughs."""
        if not self.enabled:
            return self._demo_fallback()

        await self.connect()
        assert self._driver is not None

        demo_deps = [
            ("web-frontend", "api-gateway"),
            ("api-gateway", "payments-api"),
            ("api-gateway", "user-service"),
            ("payments-api", "postgres-primary"),
            ("user-service", "postgres-primary"),
            ("payments-api", "redis-cache"),
        ]
        for src, tgt in demo_deps:
            await self.add_dependency(source=src, target=tgt, environment=environment)

        await self.record_incident(
            title="Elevated 5xx on payments-api",
            service="payments-api",
            severity="critical",
            runbook="payments-api-incident",
            environment=environment,
        )
        await self.record_incident(
            title="CI lint failures on api repo",
            service="api-gateway",
            severity="warning",
            runbook="cicd-lint-fix",
            environment=environment,
        )
        await self.record_deployment(
            service="api-gateway",
            pipeline="acme/api/.github/workflows/ci.yml",
            status="failed",
            environment=environment,
        )
        await self.record_deployment(
            service="api-gateway",
            pipeline="acme/api/.github/workflows/ci.yml",
            status="success",
            environment=environment,
        )

        return await self.get_graph(environment=environment)

    async def get_impact_analysis(self, service_name: str, *, environment: str | None = None) -> dict[str, Any]:
        """Return upstream/downstream blast radius for a service."""
        if not self.enabled:
            return self._demo_impact(service_name)

        await self.connect()
        if not self._driver:
            return self._demo_impact(service_name)

        params: dict[str, Any] = {"service": service_name}
        env_filter = ""
        if environment:
            params["environment"] = environment
            env_filter = "AND coalesce(n.environment, 'staging') = $environment"

        async with self._driver.session() as session:
            downstream = await session.run(
                f"""
                MATCH (s:Service {{name: $service}})-[:DEPENDS_ON*1..5]->(n:Service)
                WHERE true {env_filter.replace('n.', 'n.')}
                RETURN DISTINCT n.name AS name
                """,
                params,
            )
            upstream = await session.run(
                f"""
                MATCH (n:Service)-[:DEPENDS_ON*1..5]->(s:Service {{name: $service}})
                WHERE true {env_filter.replace('n.', 'n.')}
                RETURN DISTINCT n.name AS name
                """,
                params,
            )
            incidents = await session.run(
                """
                MATCH (i:Incident)-[:AFFECTS]->(s:Service {name: $service})
                RETURN i.id AS id, i.title AS title, i.severity AS severity
                ORDER BY i.severity DESC
                LIMIT 20
                """,
                params,
            )

        downstream_services = [r["name"] async for r in downstream]
        upstream_services = [r["name"] async for r in upstream]
        related_incidents = [
            {"id": r["id"], "title": r["title"], "severity": r["severity"]} async for r in incidents
        ]

        return {
            "service": service_name,
            "environment": environment,
            "downstream": downstream_services,
            "downstream_count": len(downstream_services),
            "upstream": upstream_services,
            "upstream_count": len(upstream_services),
            "related_incidents": related_incidents,
            "blast_radius_score": min(1.0, (len(downstream_services) + len(upstream_services)) / 10),
        }

    async def correlate_incidents(self, *, environment: str | None = None, limit: int = 10) -> list[dict[str, Any]]:
        """Find services with multiple correlated incidents."""
        if not self.enabled:
            return [{"service": "payments-api", "incident_count": 2, "severity": "critical"}]

        await self.connect()
        if not self._driver:
            return []

        params: dict[str, Any] = {"limit": limit}
        query = """
            MATCH (i:Incident)-[:AFFECTS]->(s:Service)
        """
        if environment:
            query += " WHERE coalesce(s.environment, 'staging') = $environment"
            params["environment"] = environment
        query += """
            WITH s, count(i) AS incident_count, collect(i.severity) AS severities
            WHERE incident_count >= 2
            RETURN s.name AS service, incident_count, severities
            ORDER BY incident_count DESC
            LIMIT $limit
        """
        async with self._driver.session() as session:
            result = await session.run(query, params)
            return [
                {
                    "service": r["service"],
                    "incident_count": r["incident_count"],
                    "severities": r["severities"],
                }
                async for r in result
            ]

    async def record_infrastructure(
        self,
        *,
        name: str,
        resource_type: str,
        provider: str,
        environment: str = "staging",
        depends_on: list[str] | None = None,
    ) -> None:
        await self.connect()
        if not self._driver:
            return
        async with self._driver.session() as session:
            await session.run(
                """
                MERGE (n:Infrastructure {name: $name})
                SET n.resource_type = $resource_type,
                    n.provider = $provider,
                    n.environment = $environment
                """,
                name=name,
                resource_type=resource_type,
                provider=provider,
                environment=environment,
            )
            for dep in depends_on or []:
                await session.run(
                    """
                    MERGE (n:Infrastructure {name: $name})
                    MERGE (s:Service {name: $dep})
                    SET s.environment = $environment
                    MERGE (n)-[:HOSTS]->(s)
                    """,
                    name=name,
                    dep=dep,
                    environment=environment,
                )

    def _demo_impact(self, service_name: str) -> dict[str, Any]:
        deps = {
            "api-gateway": {"downstream": ["payments-api", "user-service"], "upstream": ["web-frontend"]},
            "payments-api": {"downstream": ["postgres-primary"], "upstream": ["api-gateway"]},
        }
        info = deps.get(service_name, {"downstream": [], "upstream": []})
        return {
            "service": service_name,
            "downstream": info["downstream"],
            "downstream_count": len(info["downstream"]),
            "upstream": info["upstream"],
            "upstream_count": len(info["upstream"]),
            "related_incidents": [],
            "blast_radius_score": len(info["downstream"]) / 10,
        }

    def _demo_fallback(self) -> KnowledgeGraphResponse:
        """In-memory graph when Neo4j is disabled (unit tests / offline)."""
        nodes = [
            GraphNode(id="web-frontend", label="web-frontend", type="Service", properties={}),
            GraphNode(id="api-gateway", label="api-gateway", type="Service", properties={}),
            GraphNode(id="payments-api", label="payments-api", type="Service", properties={}),
            GraphNode(
                id="inc-1",
                label="Elevated 5xx on payments-api",
                type="Incident",
                properties={"severity": "critical"},
            ),
        ]
        edges = [
            GraphEdge(
                id="e1", source="web-frontend", target="api-gateway", type="DEPENDS_ON", properties={}
            ),
            GraphEdge(
                id="e2", source="api-gateway", target="payments-api", type="DEPENDS_ON", properties={}
            ),
            GraphEdge(id="e3", source="inc-1", target="payments-api", type="AFFECTS", properties={}),
        ]
        return KnowledgeGraphResponse(
            nodes=nodes,
            edges=edges,
            stats={"services": 3, "incidents": 1, "edges": 3},
        )


_kg_service: KnowledgeGraphService | None = None


def get_knowledge_graph_service() -> KnowledgeGraphService:
    global _kg_service
    if _kg_service is None:
        _kg_service = KnowledgeGraphService()
    return _kg_service
