# Agent timers

A shop holds an order for half an hour while it waits to be paid. Placing the order
sets a timer, paying cancels it, and an order nobody pays for expires by itself.

An agent's timers are **experimental**: they carry no compatibility promise yet.

## The idea

Without timers, something has to come round every few minutes and look for old
orders. A cron job can do that, but it has to know about every basket, and an order
expires whenever the job next runs.

A timer belongs to the agent that needs it. The agent declares what happens with
`on timer`, and its own handlers say when. Until then the agent can sleep: on
Cloudflare the timer wakes its Durable Object, even if the Worker has been deployed
again in between.

The schedule is part of the handler's commit. An order is never stored without its
timer, and a handler that faults schedules nothing.

## Walkthrough

1. **`bynk.toml`** opts in:

   ```toml
   [unstable]
   allow = ["bynk.agent.timers"]
   ```

2. [`src/shop/orders.bynk`](src/shop/orders.bynk): `Basket` holds one shopper's
   orders. Placing one sets its timer:

   ```bynk
   do orders.put(order, Unpaid)
   do self.timers.expire(order).after(PayWithin)
   ```

   A timer is its name and what it is given, so each order has one of its own.
   Setting it again would move it, not add a second. Paying cancels it:

   ```bynk
   do orders.put(order, Paid)
   do self.timers.expire(order).cancel()
   ```

   When the timer runs, it looks before it changes anything:

   ```bynk
   on timer expire(order: OrderId) -> Effect[()] given Logger {
   	let Some(Unpaid) <- orders.get(order) else {
   		do Logger.warn("a timer ran for an order that isn't waiting to be paid")
   	}
   	do orders.put(order, Expired)
   }
   ```

   That check means the timer is right by itself. It doesn't rely on every other
   handler remembering to cancel.

3. [`tests/shop/orders.bynk`](tests/shop/orders.bynk): nothing waits for half an
   hour. `advance Clock by` moves the test clock and runs the timers that fall due,
   so one case looks a minute before the order expires and again when it does:

   ```bynk
   advance Clock by 29.minutes
   let before <- Basket("ada").find("o1")
   expect before == Some(Unpaid)
   advance Clock by 1.minute
   let after <- Basket("ada").find("o1")
   expect after == Some(Expired)
   ```

   `fire` runs a timer at once. Two cases use it to show that running the timer a
   second time, or for an order already paid, does no harm.

4. [`tests/shop/worker.bynk`](tests/shop/worker.bynk): the same story `as system`,
   over HTTP, with the timer running inside the Worker.

## Before you copy it

- **A timer can be late, but never early.** An order can still be paid in the
  moments between falling due and the timer running.
- **A timer that faults is tried again**, five times in all, and what it wrote to
  the store is undone each time. An email or a `Fetch` can't be undone, so if your
  timer sends one, [claim it first](../idempotency/).
- **The payment route stands in for a payment provider.** A real shop would wait for
  the provider's [signed webhook](../verify-webhooks/), not take the shopper's word.

## Run it

```sh
bynk test .
bynk dev -- --var SHOP_JWT_SECRET:dev-secret
```

With `bynk dev` running, each request needs an `Authorization: Bearer <jwt>` header
signed with that secret. `PUT /orders/o1` places an order,
`POST /orders/o1/payment` pays for it, and `GET /orders/o1` says how it stands. To
see one expire without a long wait, shorten `PayWithin`.

## Read next

- [Timers](https://bynk-lang.org/reference/agents/#timers): scheduling, retries, and
  changing a timer that is already pending
- [Testing an agent's timers](https://bynk-lang.org/reference/testing/#testing-timers)
- Sibling projects: [`scheduled-jobs`](../scheduled-jobs/), for work that runs by the
  calendar and belongs to no agent, and
  [`agent-state-machine`](../agent-state-machine/), for agents themselves.
