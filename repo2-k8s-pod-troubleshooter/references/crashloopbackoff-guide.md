# CrashLoopBackOff & Exit Codes Guide

`CrashLoopBackOff` indicates that a container started, failed/exited, and the kubelet is now repeatedly restarting it with exponential backoff delay (10s, 20s, 40s... up to 5 minutes).

---

## 1. Exit Code Matrix

| Exit Code | Signal / Type | Primary Meaning | Common Causes |
| :--- | :--- | :--- | :--- |
| **0** | Success / Completed | Container exited cleanly | Command ran to completion (e.g., batch script in deployment instead of long-running daemon). |
| **1** | Application Error | Generic uncaught exception | Missing required environment variables, syntax errors, failed DB migration. |
| **126** | Cannot Execute | Command invoked cannot be executed | Missing execute permissions (`chmod +x`), binary architecture mismatch (x86_64 vs arm64). |
| **127** | Command Not Found | File or command not found in PATH | Typo in `entrypoint` / `cmd`, missing shell (`/bin/sh`) in minimal distroless image. |
| **137** | SIGKILL (128 + 9) | Immediate process termination | OOMKiller (memory limit exceeded) or killed by Kubernetes liveness probe timeout. |
| **139** | SIGSEGV (128 + 11) | Segmentation fault | Memory access violation in native library (C/C++, JNI, Go cgo). |
| **143** | SIGTERM (128 + 15) | Graceful termination request | PreStop hook ran, deployment rollout evicted pod, or graceful shutdown timed out. |

---

## 2. Fast Triaging Commands

### View Previous Container Logs
When a container is in a CrashLoop, standard `kubectl logs` only shows the current dying container. The previous container logs hold the real exception:
```bash
kubectl logs <pod-name> -c <container-name> --previous
```

### Check Container Termination Details
```bash
kubectl get pod <pod-name> -o jsonpath='{range .status.containerStatuses[*]}{.name}{"\t"}{.state.waiting.reason}{"\tLast Exit: "}{.lastState.terminated.exitCode}{"\tReason: "}{.lastState.terminated.reason}{"\n"}{end}'
```

### Inspect Pod Events
```bash
kubectl describe pod <pod-name> | grep -A 15 -i "Events:"
```
