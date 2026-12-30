# Events

In-system publish and subscribe. A checkout announces each order as an
`OrderPlaced` event. Three other contexts, loyalty points, a sales tally and a
count per channel, hear it and react, and the checkout never names any of them.

## The idea

A context declares an `event`, a typed record of something that happened, and
emits it with the `Events` capability. Any other context that `consumes` the
publisher can subscribe with a `from Events(E)` service. The compiler wires the
delivery, so the publisher's code has no list of listeners to keep up to date.

What that buys you:

- **Decoupling.** `shop.orders` has no idea that its listeners exist. A new listener is a new service in its own context, and the checkout
  doesn't change.
- **Ownership.** Only the context that declares an event may emit it. A
  subscriber can see `OrderPlaced` but can't forge one.
- **Filtering in the header.** A subscription can carry a pattern, so the
  loyalty scheme only runs for domestic orders. Every subscriber is still
  delivered every emission; its generated handler drops the ones that don't
  match before your code runs.
- **Honest delivery.** Delivery is at least once, so a subscriber with effects
  must cope with seeing an order twice. Every subscriber here dedups on the
  order's own id, inside the agent handler that does the work, so the check and
  the update commit together or not at all.
- **Room to change.** An event can gain a field with a default, and a listener
  that needs the new field can ask for the versions that have it.

## Walkthrough

1. [`src/shop/orders.bynk`](src/shop/orders.bynk): the publisher. It declares
   the event and emits it only after an order passes its check, so a refused
   order is never announced. `channel` came later, and has a default for the
   orders already on their way:

   ```bynk
   event OrderPlaced @schema(2) = {
   	orderId: String,
   	customer: String,
   	region: Region,
   	totalPence: Int,
   	channel: Channel = Channel.Web,
   }
   ```

   The compiler keeps count of an event's shapes in `bynk.schema.lock`, so it
   knows that this is version 2. `@schema(2)` says so in the source as well, and
   a wrong number fails the build.

2. [`src/shop/loyalty.bynk`](src/shop/loyalty.bynk): a filtered subscriber.
   It ignores international orders through its header pattern. The `Points`
   agent refuses an order it has already awarded:

   ```bynk
   on call award(orderId: String, points: Int) -> Effect[()] given Clock {
   	let seen <- awarded.get(orderId)
   	match seen {
   		Some(_) => (),
   ```

   Why `orderId` and not the envelope's `eventId`? A redelivery repeats the
   `eventId`, but a customer resubmitting a checkout that timed out produces a
   second emission with a fresh one. Only the order id catches both. And why in
   the agent, not with the `Idempotency` capability? Its `dedup` and `remember`
   are separate calls from the award, so a fault between them could lose the
   points or award them twice. The agent's store commits the mark and the
   balance as one.

   Its `delivery` section says how hard to try when the handler fails. Every
   subscriber has its own, so patience here costs the other listeners nothing:

   ```bynk
   delivery {
   	retries: 8,
   	retryDelay: 30.seconds,
   }
   ```

   Cloudflare does the retrying, so no test here can show it. The
   [reference](https://bynk-lang.org/book/concepts/events/understand-events/#delivery-settings)
   lists the settings.

3. [`src/shop/sales.bynk`](src/shop/sales.bynk): an unfiltered subscriber
   that tallies every order, whatever its region, and dedups the same way.
4. [`src/shop/channels.bynk`](src/shop/channels.bynk): a subscriber that asks for
   a version. An old order's `channel` reads as `Web` when nobody knows what it
   was, so this one leaves old orders out:

   ```bynk
   service CountChannel from Events(OrderPlaced) via schema(2..) {
   ```
5. [`tests/shop/orders.bynk`](tests/shop/orders.bynk): the publisher alone.
   `Events` is a double under test, so a case checks the emission with
   `expect Events.emit called once`, and `called 0 times` for a refused order.
6. [`tests/shop/loyalty.bynk`](tests/shop/loyalty.bynk): the subscriber
   alone. `AwardPoints.event(e)` delivers one event through the same
   generated handler the fan-out uses, so the pattern filter applies. Delivering
   the same order twice earns its points once, whatever the envelope says:

   ```bynk
   let _ <- AwardPoints.event(order("o-1", Region.Domestic))
   let _ <- AwardPoints.event(order("o-1", Region.Domestic))
   let points <- Points("ada").current()
   expect points == 25
   ```

7. [`tests/shop/sales.bynk`](tests/shop/sales.bynk): the second listener
   counts the international order that loyalty ignored, and counts a
   redelivered order once.
8. [`tests/shop/channels.bynk`](tests/shop/channels.bynk): passes an envelope
   to deliver the same order as version 1 and as version 2. Only the second is
   counted.

Each side is tested without the other. That's the decoupling again: the
publisher's suite runs no subscriber, and the subscribers' suites need no
checkout.

## Run it

```sh
bynk test .
```

## Read next

- [Understand events](https://bynk-lang.org/book/guides/events/understand-events/)
- [Delivering an event](https://bynk-lang.org/book/reference/testing/#event-address)
  in the testing reference
- [First-party `bynk` capabilities](https://bynk-lang.org/book/reference/bynk-capabilities/),
  for `Events`, and `Idempotency` for dedup without an agent
- Showcase: [`queues`](../queues/) for point-to-point messages with retries,
  [`agent-state-machine`](../agent-state-machine/) for the agents that hold the
  points, and [`testing`](../testing/) for doubles and suites.
