# URLs

A newsletter's links are tidied before it goes out. The tracking comes off the ones
we were given, and we add links of our own to a search page and to topics.

## The idea

A URL looks like text that you can cut and join. Then somebody searches for
`salt & pepper`, and the `&` splits the query in two.

`bynk.url` takes an address apart into a record. Changing a link is then changing a
list or a field, and `format` puts the escapes back. `parse` gives an `Option`,
because not all text is an address, and it repairs nothing.

## Walkthrough

1. [`src/newsletter/links.bynk`](src/newsletter/links.bynk): removing tracking is a
   filter over the query:

   ```bynk
   Some(u) => format(Url { ...u, query: u.query.filter((p) => !isTracking(p.name)) }),
   ```

   `withParam` escapes what it's given. A path is kept as written, so a name going
   into one is escaped first:

   ```bynk
   format(Url { ...site, path: "/topics/\(topic.percentEncode())" })
   ```

2. [`tests/newsletter/links.bynk`](tests/newsletter/links.bynk): besides the
   examples, a property says that any topic at all comes back from its own link. The
   runner tries it with text you wouldn't think of:

   ```bynk
   for all topic: String {
   	expect topicOf(topicLink(Site, topic)) == Some(topic)
   }
   ```

## Run it

```sh
bynk test .
```

## Read next

- [`bynk.url`](https://bynk-lang.org/reference/stdlib/bynk-url/) in the library
  reference
- Sibling projects: [`regular-expressions`](../regular-expressions/), for finding the
  links, and [`typed-html`](../typed-html/), for putting them on a page safely.
