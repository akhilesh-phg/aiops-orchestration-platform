/**
 * Phase 2 load test — k6 smoke test for API gateway performance validation.
 *
 * Run: k6 run scripts/loadtest/k6-smoke.js
 * Env:  BASE_URL=http://localhost:8000
 */
import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";

export const options = {
  stages: [
    { duration: "30s", target: 10 },
    { duration: "1m", target: 25 },
    { duration: "30s", target: 0 },
  ],
  thresholds: {
    http_req_duration: ["p(95)<500"],
    http_req_failed: ["rate<0.01"],
  },
};

export default function () {
  const health = http.get(`${BASE_URL}/health`);
  check(health, { "health ok": (r) => r.status === 200 });

  const agents = http.get(`${BASE_URL}/api/v1/agents`);
  check(agents, { "agents list": (r) => r.status === 200 || r.status === 401 });

  const connectors = http.get(`${BASE_URL}/api/v1/connectors`);
  check(connectors, { "connectors list": (r) => r.status === 200 || r.status === 401 });

  sleep(1);
}
