# HTTP errors

A shop reserves stock over HTTP, and its old tills report their takings. The
project is about what each client is told when something goes wrong: the right
status, chosen in one place, in a shape that client can read.

## The idea

A request can be refused by two different parties:

- **The program**, for a reason its own rules know about. That is a value, here
  an `OrderError`, and a plain function turns it into a status. A `match` in that
  function covers every variant, so a new kind of failure doesn't compile until
  it has an answer.
- **The router**, before any handler runs, because the request isn't well formed.
  It answers a `400`, `405`, `413` or `415` by itself.

Both answer in Bynk's own error shape unless the service says otherwise. There
are two ways to say so. `errors { format: problem }` switches to RFC 9457
problem details, a standard shape for errors. `on rejected` is for a client that
expects something of its own: it gets the router's reason and writes the body.
It can't change the status.

## Walkthrough

1. [`src/shop/orders.bynk`](src/shop/orders.bynk): the domain error, its one
   mapping, and the standard format:

   ```bynk
   fn refusal(e: OrderError) -> HttpResult[Reservation] {
   	match e {
   		NotSold => NotFound,
   		OutOfStock(left) => Conflict("only \(left) left"),
   	}
   }
   ```

   A handler unwraps the good case and hands the rest to `refusal`:

   ```bynk
   let Ok(reservation) <- Shelf(sku).reserve(body.quantity) else match { Err(e) => refusal(e) }
   ```

   With `format: problem`, a shortage is sent as `application/problem+json`:

   ```json
   { "type": "about:blank", "title": "Conflict", "status": 409, "detail": "only 1 left" }
   ```

2. [`src/shop/tills.bynk`](src/shop/tills.bynk): the same idea for tills that
   can't be changed. `RawError` sends a body the service writes itself, and
   `on rejected` does that for the router's refusals:

   ```bynk
   PayloadTooLarge(_) => RawError(PayloadTooLarge, tillError("TOO_LONG"), "application/json"),
   ```

3. [`tests/shop/refusals.bynk`](tests/shop/refusals.bynk): the mapping alone, in
   process, because it's only a function.
4. [`tests/shop/orders.bynk`](tests/shop/orders.bynk) and
   [`tests/shop/tills.bynk`](tests/shop/tills.bynk): both kinds of refusal over
   the wire. `Wire(…)` sends text that a typed argument couldn't hold, so the
   router has something to refuse.

## Run it

```sh
bynk test .
bynk dev
```

## Read next

- [Map a domain error to a status once](https://bynk-lang.org/book/guides/entry-points/map-a-domain-error-to-a-status/)
- [Problem details](https://bynk-lang.org/reference/http/#problem-details) and
  [rendering rejections](https://bynk-lang.org/reference/http/#rendering-rejections)
- Sibling projects: [`results-and-optionals`](../results-and-optionals/), for errors
  as values, and [`refined-types`](../refined-types/), for the checks the router makes.
