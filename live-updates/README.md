# Live updates

A customer watches their order go from received to cooking to ready, without
reloading the page. The browser's own `EventSource` does the listening, so
there's no library and no WebSocket.

## The idea

Server-sent events are an ordinary HTTP answer whose body is a list of small
events. The browser handles the awkward part: when the answer ends or the
connection drops, it asks again, and sends the `id` of the last event it saw in
`Last-Event-ID`.

What's left for the program is to know what came after that id. Bynk keeps no
history of events, so the `Order` agent keeps every step. A browser that was in
a tunnel for a minute misses nothing.

Use events when only the server has something to say. When the browser needs to
talk back, use a [WebSocket](../websocket/).

## Walkthrough

1. [`src/kitchen/orders.bynk`](src/kitchen/orders.bynk): a step becomes an event
   with a name, an `id` and how long to wait before asking again:

   ```bynk
   SseEvent {
   	data: Json.encode(step.stage),
   	event: Some("stage"),
   	id: Some("\(step.number)"),
   	retry: Some(2.seconds),
   }
   ```

   The route sends the steps after the one the browser names. Its type,
   `HttpResult[(), SseEvent]`, says what the `Streaming` answer carries. A browser
   that has seen `Ready` gets a `204`, which is how HTTP tells an `EventSource` to
   stop asking.

2. [`tests/kitchen/orders.bynk`](tests/kitchen/orders.bynk): a case collects the
   stream and reads the events:

   ```bynk
   Streaming(s) => {
   	let events <- s.collect()
   	expect events.map((e) => e.id) == [Some("2"), Some("3")]
   }
   ```

On the page, this is all there is:

```js
const feed = new EventSource("/orders/A-104/feed");
feed.addEventListener("stage", (e) => show(JSON.parse(e.data).kind));
```

Each answer here ends as soon as it has caught up, so a new step takes up to two
seconds to show. A stream that stays open between events needs a heartbeat, so
that a proxy doesn't close it:
[`.heartbeat(15.seconds)`](https://bynk-lang.org/reference/http/#heartbeats).

To keep to one idea, anybody may move an order on here. In a real shop that route
is for the kitchen, and
[`actors-and-authorisation`](../actors-and-authorisation/) shows how to say so.

## Run it

```sh
bynk test .
bynk dev
```

## Read next

- [Structured events](https://bynk-lang.org/reference/http/#structured-events) and
  [resuming after a dropped connection](https://bynk-lang.org/reference/http/#resuming-after-a-dropped-connection)
- Sibling projects: [`websocket`](../websocket/), for talking both ways, and
  [`agent-state-machine`](../agent-state-machine/), for an order that can't skip a
  step.
