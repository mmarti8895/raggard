# 1.2 Independent comparison

Run `node --test --experimental-test-coverage --test-coverage-include="**/evidence-journey.mjs" --test-coverage-lines=100 --test-coverage-branches=100 --test-coverage-functions=100 nexus/tests/evidence-journey.test.mjs`.

Before comparison, ten negative controls failed with “Missing expected exception” (exit 1). The positive control alone passed. After implementing the fixed client list and comparison with the 25 original bytes, all 11 passed. The helper reached 100% lines, branches and functions. U passed all 45 existing targeted checks. Strict validation passed. The expected SHA-256 is `612648759f511e22cc41c413c296235bf5622750b880721fd8e67856b6ececd2`. These are unit observations only.
