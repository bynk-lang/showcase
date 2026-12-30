# Queue batches

Electricity meters put a reading on a queue every few minutes. The billing
system would rather have fifty readings in one request than fifty requests, so
the consumer takes them a batch at a time.

## The idea

Cloudflare always delivers a queue in batches. With `on message`, Bynk hands them
to you one by one. With `on batch` you get the whole list, which is what you want
when one call can do the work for many messages.

The danger with a batch is that one bad message makes the rest be sent again. An
`on batch` handler avoids that by naming the messages to retry, and every other
one is acknowledged. Each message comes with a `handle`, which is the only way to
name it.

## Walkthrough

1. [`src/meters/readings.bynk`](src/meters/readings.bynk): `delivery` sets how
   big a batch gets, how long it waits to fill, and where a reading goes when it
   keeps failing:

   ```bynk
   delivery {
   	batchSize: 50,
   	batchWait: 10.seconds,
   	retries: 5,
   	retryDelay: 1.minute,
   	deadLetter: "meter-readings-failed",
   }
   ```

   Billing answers with the ids it couldn't take, and only those are retried:

   ```bynk
   Ok(busy) => BatchResult {
   	retry: good.filter((i) => busy.contains(i.message.id)).map((i) => i.handle),
   },
   ```

   A reading below zero will never be right, so it's dropped, not retried. If
   billing gives no answer we don't know what it kept, so everything goes again.
   That's safe because billing keeps one reading per id.

2. [`tests/meters/readings.bynk`](tests/meters/readings.bynk): `billing.batch(…)`
   delivers a list, and the answer says what became of each position in it:

   ```bynk
   expect r.acked == [0, 2]
   expect r.retried == [1]
   ```

3. [`tests/meters/billing.bynk`](tests/meters/billing.bynk) runs the real provider
   against a stubbed network, and checks that a missing token sends nothing and
   loses nothing.

## Run it

```sh
bynk test .
```

## Read next

- [Batch handler](https://bynk-lang.org/reference/queue/#batch-handler) and
  [delivery policy](https://bynk-lang.org/reference/queue/#delivery-policy) in the
  queue reference
- Sibling projects: [`queues`](../queues/), for one message at a time and for
  sending, and [`idempotency`](../idempotency/), for work that must not happen
  twice.
