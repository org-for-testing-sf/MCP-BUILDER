# OOMKilled (Exit Code 137) Deep Dive Guide

When a Kubernetes container exceeds its configured `resources.limits.memory`, the Linux kernel's Out-Of-Memory (OOM) killer terminates the process using `SIGKILL` (signal 9, giving exit code `128 + 9 = 137`).

## 1. Differentiating Pod OOM vs Node OOM

1. **Pod-level OOM**:
   - The container exceeded its specific memory limit (`resources.limits.memory`).
   - The node still has free memory.
   - Exit code: `137`, termination reason: `OOMKilled: true`.

2. **Node-level OOM**:
   - The entire worker node ran out of memory.
   - The kernel terminates pods based on `oom_score_adj` (BestEffort pods killed first, then Burstable, Guaranteed killed last).
   - Node status displays `MemoryPressure: True`.

---

## 2. JVM Applications in Containers

JVM applications frequently get OOMKilled because of memory overhead outside the Java heap:

$$\text{Total Memory} = \text{Heap} (-Xmx) + \text{Metaspace} + \text{Direct Memory (NIO)} + \text{Thread Stacks} + \text{Native Code/GC}$$

### Golden Rule for JVM Pods
Ensure container memory limit is at least **25%–30% larger** than `-Xmx`:
- If container limit is `2Gi`, set `-Xmx1400m` or use `-XX:MaxRAMPercentage=70.0`.
- Enable cgroup awareness: `-XX:+UseContainerSupport` (default on Java 11+).

---

## 3. Step-by-Step Remediation

1. Verify last termination was OOMKilled:
   ```bash
   kubectl get pod <pod-name> -o jsonpath='{.status.containerStatuses[*].lastState.terminated.reason}'
   ```
2. Inspect peak memory usage prior to crash via Prometheus/Datadog or Metrics Server:
   ```bash
   kubectl top pod <pod-name> --containers
   ```
3. If memory increases monotonically without plateauing, capture a heap dump or CPU/memory profile to detect leaks:
   ```bash
   jcmd <pid> GC.heap_dump /tmp/dump.hprof
   ```
4. Adjust memory request and limit in the deployment manifest, ensuring reasonable headroom.
