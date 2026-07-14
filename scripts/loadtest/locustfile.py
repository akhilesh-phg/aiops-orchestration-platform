"""Phase 2 load test — Locust scenario for sizing guide validation.

Run: locust -f scripts/loadtest/locustfile.py --host http://localhost:8000
"""

from locust import HttpUser, between, task


class AIOpsPlatformUser(HttpUser):
    wait_time = between(0.5, 2)

    @task(3)
    def health(self) -> None:
        self.client.get("/health")

    @task(2)
    def list_agents(self) -> None:
        self.client.get("/api/v1/agents")

    @task(2)
    def list_connectors(self) -> None:
        self.client.get("/api/v1/connectors")

    @task(1)
    def knowledge_graph(self) -> None:
        self.client.get("/api/v1/knowledge-graph")

    @task(1)
    def classify_sample(self) -> None:
        self.client.post(
            "/api/v1/classification/classify",
            json={"content": "Internal deployment notes for api-gateway service"},
        )
