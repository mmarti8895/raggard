# Legacy qualifier credential correction

Data shape: existing normal and stalled connection DSNs gain one explicit nonempty synthetic password. No new ambient environment state or wrapper API.

Throughput checkpoint: one scratch worker owns qualify.py and new capture tests; independent review is read-only; lead owns all eight downstream pin updates and execution. No repository source edit until worker freeze.

1. Preserve final Probe17 and original qualifier/test/source bytes.
2. Write failing capture tests for both real construction paths and failed-proof ordering.
3. Add only the synthetic password at both DSN sites; exercise missing/empty mutants.
4. Review correction, integrate and propagate source pins in recorded dependency order.
5. Run affected regressions and reviewed candidate normal/signals, historical provenance and namespace/index preflights.
6. Persist review, measurements, limitations and traceability without claiming full dependency acceptance.
