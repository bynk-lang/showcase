# HTTP caching

A staff handbook is read often and edited now and then. A reader who already has
the current page isn't sent it again, the opening hours are kept for an hour
without asking, and two people editing one page can't undo each other's work.

## The idea

Caching asks two questions about an answer:

- **Has it changed?** The code can work this out, so Bynk does. A `GET` that
  answers JSON gets an `ETag`, a hash of its body, and a reader who sends it back
  in `If-None-Match` gets a `304` with no body. When the program already has a
  better tag, such as a version number, `RawTagged` sends that one.
- **For how long may a reader not ask?** Only you can judge that, so a route
  declares it with `@cache`. The default is to ask every time, and a window is
  `private` unless you write `scope: public`. For an answer that must never be
  kept, there is `@cache(noStore: true)`.

The same tag protects a write. An editor sends the tag of the page they read in
`If-Match`, and the edit is refused with `412` if the page has moved on.

## Walkthrough

1. [`src/handbook/pages.bynk`](src/handbook/pages.bynk): a page's tag is its
   version, so reading one costs no hashing:

   ```bynk
   RawTagged(Bytes.fromUtf8(page.text), "text/plain; charset=utf-8", tag(page.version))
   ```

   An edit has to name the version it changes. The router doesn't check
   `If-Match` itself, because only the program knows the current version. The
   `Entry` agent does it, in the same handler as the write, so nothing can happen
   in between:

   ```bynk
   if ifMatch != tag(page.version) {
   	Stale
   } else {
   ```

   The opening hours are the same for everyone, so shared caches may keep them:

   ```bynk
   @cache(maxAge: 1.hour, scope: public)
   on GET("/hours") () -> Effect[HttpResult[Hours]] by Visitor {
   ```

2. [`tests/handbook/pages.bynk`](tests/handbook/pages.bynk): the conversation over
   the wire. A case sends the header a browser would, and sees the `304`:

   ```bynk
   let r <- api.GET("/pages/:slug", "expenses", RequestHeaders.of(["If-None-Match: \"v1\""])) by Visitor
   expect r is NotModified
   ```

   Another has two editors start from version 1. The first saves version 2, and
   the second is told the page changed.

`@cache` only sets the header, which browsers and other caches follow. To keep
answers at Cloudflare's edge as well, a context declares an `EdgeCache`.

## Run it

```sh
bynk test .
bynk dev
```

## Read next

- [Caching](https://bynk-lang.org/reference/http/#caching) in the HTTP reference,
  and [conditional writes](https://bynk-lang.org/reference/http/#conditional-writes)
- [Cache at the edge](https://bynk-lang.org/book/guides/effects-and-capabilities/cache-at-the-edge/)
- Sibling projects: [`serve-a-page`](../serve-a-page/) and
  [`files-in-r2`](../files-in-r2/), for other `Raw` responses, and
  [`agent-state-machine`](../agent-state-machine/), for the agent that keeps a page.
