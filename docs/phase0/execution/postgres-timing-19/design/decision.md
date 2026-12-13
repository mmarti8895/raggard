# Timing19 diagnostic contract

Use a source-hash-locked derived copy of only stalled_child. Sparse timestamp calls are the sole function-body delta; removing them must recover the original source/AST. Keep canonical module globals and __file__ for artifact roots; compile the derived body with a distinct diagnostic filename. The two independent design analyses prefer this over vendor/function wrappers or a global profiler.

Events contain fixed stage names and monotonic timestamps. Emit begin/end around verification, activation, identity and managed close; distinguish normal return, exception propagation, loop exit and cleanup. Never fabricate missing ends. Existing stdout observations, proof ordering, synthetic credential, private Unix peer, pool close timeout and exception handling stay intact. Timestamp I/O can perturb timing and is not calibrated.

The parent uses the existing process supervisor with the same3s total pre-spawn deadline, output bounds, process-group termination and prlimit values. Clean pinned host -I -B -S remains mandatory. Source/host/observer integrity checks precede loading/launch. The child invokes the existing main route to retain resource setup and repeats the full existing artifact proof before activation. Only one fresh managed diagnostic run is planned after code/test review. It starts no PostgreSQL server and never constitutes qualification acceptance.

Cleanup observations must state exact scope: child exit, private socket filesystem entry and matching kernel socket state are distinct. Preserve any partial-stage or failed diagnostic receipt. No timeout, artifact, guard or classification change is authorized by this diagnostic contract.
