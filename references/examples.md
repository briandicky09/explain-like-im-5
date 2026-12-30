# Worked examples

These show the level to aim for. The point is always the same: simpler words, same facts.

## 1. Rewrite a buzzword-heavy paragraph

**Before**

> Our robust, scalable orchestration layer leverages event-driven paradigms to facilitate near-real-time data ingestion across heterogeneous sources. The pipeline guarantees at-least-once delivery and retries five times with exponential backoff capped at 30 seconds. It must not be used for payments over $10,000 without manual review by 17:00 UTC.

**After**

> Our orchestration layer — the part that coordinates the data pipeline — can handle more work as load grows. It reacts to events as they arrive instead of checking on a fixed schedule, so it loads data from many different kinds of sources with little delay. The pipeline guarantees **at-least-once delivery**: a message may arrive more than once, but it will not be lost. When delivery fails, it retries up to five times. The wait doubles after each failure (`exponential backoff`) and never goes over 30 seconds. Payments over $10,000 must be reviewed by a person by 17:00 UTC; the pipeline must not be used for those payments without that review.

**What changed:** "robust, scalable", "leverages", "paradigms", "facilitate", "heterogeneous" and "near-real-time" became plain phrases. "At-least-once delivery" and "exponential backoff" stayed because they are exact terms, and each is explained once. The $10,000 limit, manual review, 17:00 UTC deadline, five retries, and 30-second cap are unchanged.

## 2. Explain an error

**Request**

> What does this mean and how do I fix it?
>
> ```
> ERROR in ./src/api/client.js 8:0
> Module not found: Error: Can't resolve '../lib/token' in '/Users/me/app/src/api'
> ```

**Answer**

> The build tool could not find the file or folder that `import '../lib/token'` points to. From `/Users/me/app/src/api`, the relative path `../lib/token` resolves to `/Users/me/app/src/lib/token`. The tool looked for a file such as `token.js`, `token.ts`, `token.jsx`, `token.tsx`, or `token.json`, or a `token/index.*` file, and found none.
>
> The usual causes are a typo in the path or file name, a file that has not been created or moved, a missing or unusual extension, or a capital-letter mismatch on a case-sensitive file system.
>
> Check these in order:
>
> 1. Confirm that `/Users/me/app/src/lib/token.js` (or another allowed extension) or `/Users/me/app/src/lib/token/index.js` exists.
> 2. Compare the spelling and capital letters in `../lib/token` with the real path.
> 3. Check that the file is inside `src/lib`, not one folder up or down.
> 4. Restart the dev server if you created the file after it started.

No claim is made about which cause is true, because the project has not been inspected.

## 3. Explain a term

**Request**

> What is a rate limit, in plain English?

**Answer**

> A **rate limit** is a cap on how many requests a client may make in a set time. For example, a service might allow 100 requests per minute per API key.
>
> It protects the service from overload and stops one client from using all the capacity. If you go over the limit, the service usually rejects the extra requests with HTTP status `429 Too Many Requests` and may send a `Retry-After` header.
>
> Watch out: a rate limit is not the same as a quota. A rate limit is about speed (requests per minute); a quota is about total use (requests per month).

## 4. Explain a precision pair

**Request**

> What is the difference between latency and throughput?

**Answer**

> **Latency** is how long a single request takes from start to finish. For example, an API call that takes 120 ms to return a response has a latency of 120 ms.
>
> **Throughput** is how many requests a system finishes in a given time. For example, a service that handles 500 requests per second has a throughput of 500 requests per second.
>
> Both terms stay because they measure different things. You can have low latency with low throughput (one fast request at a time), or high throughput with higher latency (many requests processed in parallel, even if each one takes longer).

## 5. Rewrite a sentence with exact constraints

**Before**

> Deployments terminate if the health check fails on three consecutive attempts spaced 10 seconds apart.

**After**

> A deployment stops if the health check fails three times in a row, with 10 seconds between attempts.

The number of failures, the "in a row" condition, and the 10-second interval are kept. "Terminate" becomes "stops"; "consecutive" becomes "in a row".

## 6. What not to do

**Too vague**

> The system is reliable and handles data well.

This drops what was guaranteed and how. Do not turn specifics into praise.

**Too childish**

> Imagine a little robot who has a toy box. The toy box is the database!

This adds an analogy that can mislead and talks down to the reader. Define the real thing instead.

**Too changed**

> Payments over $10,000 need review.

This drops the 17:00 UTC deadline and the rule that the pipeline must not be used for those payments without that review. Those are not details to drop.
