# Edge cache

Tram timetables are read by thousands of people and change a few times a year.
Cloudflare answers most of those requests from its own copy, without running this
Worker, and drops the copy when a new timetable is published.

`EdgeCache` is **experimental**: it carries no compatibility promise yet.

## The idea

`@cache` on its own is a note to browsers. Declaring an `EdgeCache` also turns on
the cache in front of the Worker, so one person's answer can serve the next.

That makes two questions worth asking about every route:

- **Is it the same for everybody?** `scope: public` says yes. The compiler refuses it
  on a route where the caller has signed in.
- **What happens when it changes?** A copy lives until its time is up, unless you
  take it away with `purge`. That's what makes a week-long cache safe here.

Only what you marked is kept. A `404` isn't, so a new line shows up at once.

## Walkthrough

1. **`bynk.toml`** opts in:

   ```toml
   [unstable]
   allow = ["bynk.cloudflare.EdgeCache"]
   ```

2. [`src/trams/timetables.bynk`](src/trams/timetables.bynk): one line turns the cache
   on, and the route says how long and for whom:

   ```bynk
   capability Edge = EdgeCache
   ```

   ```bynk
   @cache(maxAge: 7.days, scope: public)
   ```

   Publishing saves the timetable and then purges its path. `purge` can say no,
   because Cloudflare limits how many there are, and the answer passes that on:

   ```bynk
   let purged <- Edge.purge([pathOf(line)])
   ```

   A purge takes away everything that starts with the path. All the codes are three
   letters, so purging `red` can't touch another line.

3. [`tests/trams/timetables.bynk`](tests/trams/timetables.bynk): a test has no edge,
   so the cases check what the edge is told, and stub a refusal:

   ```bynk
   expect Edge.purge called once with prefixes == ["/timetables/red"]
   ```

A real service would let only staff publish.
[`actors-and-authorisation`](../actors-and-authorisation/) shows how.

## Run it

```sh
bynk test .
bynk dev
```

`bynk dev` has no edge cache either, so every request runs the Worker there. Once
deployed, ask for a page twice: the second answer says `cf-cache-status: HIT`.

## Read next

- [Cache responses at Cloudflare's edge](https://bynk-lang.org/book/guides/effects-and-capabilities/cache-at-the-edge/),
  which also says which of Cloudflare's caches to use
- Sibling projects: [`http-caching`](../http-caching/), for the headers on their
  own, and [`key-value-store`](../key-value-store/), for keeping a value instead of
  an answer.
