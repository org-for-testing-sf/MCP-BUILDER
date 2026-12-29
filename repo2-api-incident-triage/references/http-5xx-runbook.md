# HTTP 5xx Diagnostic Runbook

## HTTP 500: Internal Server Error

### Symptoms
- Application-level uncaught exceptions.
- Database connection rejection (`Too many connections`).
- Failed assertion or serialization error in application response serialization.

### Verification Steps
1. Filter Splunk/ELK logs by `status >= 500 AND status < 502` and aggregate by `exception.class`.
2. Inspect application stack traces for NullPointerExceptions, missing environment variables, or database driver timeouts.
3. Check database active connection count vs max pool size (`SELECT count(*) FROM pg_stat_activity`).

---

## HTTP 502: Bad Gateway

### Symptoms
- Ingress gateway (Kong, Envoy, Nginx, ALB) received an invalid response or reset packet from upstream service.
- Upstream container OOM-killed or killed by OS signal 9.

### Verification Steps
1. Check pod/container status: `kubectl get pods -l app=<service-name>`.
2. Look for recent restarts or termination reason `OOMKilled` in `kubectl describe pod`.
3. Verify whether target container port matches service targetPort mapping.
4. Check whether connection keepalive timeout at the ingress gateway is longer than the upstream container keepalive.

---

## HTTP 503: Service Unavailable

### Symptoms
- Upstream service is overloaded, shutting down, or failed health checks.
- Envoy/HAProxy queue overflow.

### Verification Steps
1. Inspect health check endpoint response: `curl -iv http://<service-ip>:<health-port>/healthz`.
2. Check CPU and memory utilization on application worker nodes.
3. Check thread pool executor backlog: verify whether thread pool queues are at capacity.
4. If rolling deployment is in progress, pause the deployment and inspect readiness probe timings.

---

## HTTP 504: Gateway Timeout

### Symptoms
- Upstream service took longer to respond than the configured gateway proxy timeout (typically 30s or 60s).
- Database query locks, deadlocks, or long-running full table scans.

### Verification Steps
1. Correlate upstream latency metrics (`upstream_response_time`) with database query execution times.
2. Check for active database table locks (`pg_locks` or MySQL `sys.innodb_lock_waits`).
3. Check external SaaS/API dependencies: verify if a downstream payment, CRM, or auth provider is timing out.
