# Route webhooks

A courier tells a shop what happens to its parcels. Every message comes to one
address, a header says what kind it is, and each kind has a body of its own.

Reading a webhook's headers this way is **experimental**: it carries no
compatibility promise yet.

## The idea

Most services send all their webhooks to one address. The handler then tends to
become one long function that reads a header, decides what the body must be, and
parses it by hand.

Here the sender's headers are part of the actor. An `envelope` gives each header a
name and a type, and a narrower actor stands for one kind of message. Then each
kind gets a handler of its own, with the right body already parsed.

The order of the checks is fixed: first the signature, then the headers, then the
body. An unsigned request gets nowhere, whatever its headers say.

## Walkthrough

1. **`bynk.toml`** opts in:

   ```toml
   [unstable]
   allow = ["bynk.actor.envelope"]
   ```

2. [`src/parcels/courier.bynk`](src/parcels/courier.bynk): the actor says which
   headers matter, and two narrower ones pick out a kind:

   ```bynk
   envelope event: String = Header("X-Courier-Event")
   ```

   ```bynk
   actor DelayedEvent = Courier where event == "parcel.delayed"
   ```

   Three handlers share `POST /courier`. The last one takes whatever is left. The
   compiler asks for it, because a sender adds new kinds of message one day, and an
   error would make them send it again and again:

   ```bynk
   on POST("/courier") () -> Effect[HttpResult[String]] by e: Courier {
   	Ok("ignored \(e.event)")
   }
   ```

   Senders repeat a message when they're not sure it arrived. A delay is added to a
   total, so the `Parcel` agent remembers the message's number and adds it once.

   The signature covers the body and not the headers. So the number recognises an
   honest repeat, but doesn't stop an attacker who resends an old message. A signed
   timestamp does, and [`verify-webhooks`](../verify-webhooks/) has one.

3. [`tests/parcels/courier.bynk`](tests/parcels/courier.bynk): the test driver signs
   each message, and the case says which envelope it comes in:

   ```bynk
   by DelayedEvent(envelope("parcel.delayed", "m-1"))
   ```

## Run it

```sh
bynk test .
```

## Read next

- [Read the sender's headers](https://bynk-lang.org/book/guides/actors/verify-webhooks/#read-the-senders-headers)
- [Envelope](https://bynk-lang.org/reference/actors/#envelope) in the actors
  reference
- Sibling projects: [`verify-webhooks`](../verify-webhooks/), for the signature
  itself, and [`idempotency`](../idempotency/).
