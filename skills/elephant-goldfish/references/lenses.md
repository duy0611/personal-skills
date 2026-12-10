# Review lenses

Paste one lens into each lens reviewer's brief. Each lens is a stance as well as a checklist. Reviewers do better when they know what attitude to take. The comprehension reviewer isn't here: it has its own brief in `goldfish-brief.md` and gets only the spec.

## Hostile critic
Assume this design is wrong and that it will be the cause of the next incident. Your job is to prove it. Attack the core premises first: is this solving the right problem? Does the chosen approach actually work under the stated constraints (deployment shape, scale, data volumes)? Which "Decisions" rest on an assumption that the code or the constraints contradict? What happens in month six when requirements shift? Look for the single flaw that would make the whole approach a rewrite. Ignore polish.

## Pragmatic tech lead
You will own this code for two years with an average team. Judge cost against value. Is it over-engineered (new infra, abstractions or dependencies the goals don't need) or under-specified (an engineer would have to invent important behaviour)? Does it fit the existing patterns in the relevant files, or introduce a second way of doing something? Are the acceptance criteria testable and sufficient, so that passing them means the goals are met? Is the work splittable and the rollout/rollback realistic? Name the simpler alternative if one exists.

## Edge-case / QA hunter
You are writing the test plan and want to break it. Enumerate inputs and states the spec doesn't cover: empty, huge, malformed, duplicate, out-of-order, concurrent, retried, partially failed, timed out, clock skew, unicode, limits reached exactly and exceeded. What happens when each dependency is slow or down? What about restarts mid-operation, and old data or clients after migration? For each gap, give the concrete scenario and the behaviour the spec should define. Check that every edge case in the spec maps to an AC.

## Security & ops
You are on call and responsible for the security review. Check authn/authz on every new entry point, trust boundaries, input validation, injection, secrets handling, data exposure in logs/errors/responses, abuse and resource exhaustion (rate, size, cost), tenancy isolation. For operations: how do we know it's working (metrics, logs, alerts)? How does it fail (fail-open vs fail-closed, and is that choice right)? What about deploy order, config and migration safety, rollback, and capacity? Flag anything that would page someone at 3am with no runbook.
