# Key-value store

A status page shows notices: "refunds are slow today", "search is being
rebuilt". Staff write one now and then, and everybody reads them on every visit.
A notice about planned work takes itself down.

## The idea

`Kv` is Cloudflare's key-value store: text under a name, copied close to readers.
It fits data that is **read far more than it's written**, where **being a minute
out of date does no harm**.

The price is that a change takes time to reach every reader, and two writers can
overwrite each other. When either would matter, as with stock or a balance, use
[an agent](../agent-state-machine/), which has one copy and one writer at a time.

## Walkthrough

1. [`src/status/notices.bynk`](src/status/notices.bynk): the keys are one flat
   list, so a key is built from its parts, widest first:

   ```bynk
   "notice:\(area):"
   ```

   `Kv.list` with that prefix then finds everything about one area. `Area` allows
   only letters, so no name can contain a `:` and reach into another area.

   `putTtl` writes a key that Cloudflare removes by itself. Its time is a `KvTtl`,
   which can't be under a minute, because the platform won't take less:

   ```bynk
   const PlannedWork: KvTtl = 4.hours
   ```

2. [`tests/status/notices.bynk`](tests/status/notices.bynk) writes, lists and
   deletes over the wire, against a namespace in memory. That namespace doesn't
   remove keys when their time is up, so
   [`tests/status/expiry.bynk`](tests/status/expiry.bynk) checks the time each
   write asks for:

   ```bynk
   expect Kv.putTtl called once with key == "notice:search:reindex" && ttl == 4.hours
   ```

A real status page would let only staff write.
[`actors-and-authorisation`](../actors-and-authorisation/) shows how.

## Run it

```sh
bynk test .
bynk dev
```

## Read next

- [`Kv`](https://bynk-lang.org/reference/bynk-capabilities/) in the capabilities
  reference, and
  [use several KV namespaces](https://bynk-lang.org/book/guides/effects-and-capabilities/use-several-kv-namespaces/)
- Sibling projects: [`testing`](../testing/), which decides for itself when an
  entry in `Kv` has lapsed, and [`files-in-r2`](../files-in-r2/), for things too
  big for a key.
