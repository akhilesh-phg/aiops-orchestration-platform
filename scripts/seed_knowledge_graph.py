#!/usr/bin/env python3
"""Seed knowledge graph demo data (service map + incident patterns)."""

import asyncio
import os
import sys

from api_gateway.services.knowledge_graph import get_knowledge_graph_service


async def main() -> int:
    environment = os.environ.get("ENVIRONMENT", "staging")
    service = get_knowledge_graph_service()
    try:
        graph = await service.seed_demo(environment=environment)
        print(
            f"Seeded knowledge graph ({environment}): "
            f"{graph.stats.get('services', 0)} services, "
            f"{graph.stats.get('incidents', 0)} incidents, "
            f"{graph.stats.get('edges', 0)} edges"
        )
        return 0
    except Exception as exc:
        print(f"Seed failed: {exc}", file=sys.stderr)
        return 1
    finally:
        await service.close()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
