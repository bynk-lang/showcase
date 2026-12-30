# Text and URLs

A newsletter is tidied before it goes out: find the links in the text, take the
tracking off them, and add links to our own search and topic pages.

## The idea

Text work goes wrong at the edges: a full stop that becomes part of a link, or a
reader's `&` that splits a query in two. Two tools take care of the edges:

- **Regular expressions** find a shape in running text. The pattern is a literal,
  so the compiler reads it: a mistake in it is a build error, and so is a pattern
  that a long input could make very slow.
- **`bynk.url`** takes an address apart into a record. Changing a link is then
  changing a list or a field, and `format` puts the escapes back.

## Walkthrough

1. [`src/newsletter/links.bynk`](src/newsletter/links.bynk): removing tracking is a
   filter over the query, not surgery on the text:

   ```bynk
   Some(u) => format(Url { ...u, query: u.query.filter((p) => !isTracking(p.name)) }),
   ```

   `withParam` escapes what it's given. A path is kept as written, so a name going
   into one is escaped first:

   ```bynk
   format(Url { ...site, path: "/topics/\(topic.percentEncode())" })
   ```

   | Method | Used here to |
   |---|---|
   | `matchesRegex` | ask if a whole name is a tracking parameter |
   | `findAllRegex` | find every link |
   | `findRegexNamed` | read `Issue 12: Spring` into its parts, by name |
   | `splitRegex` | split tags on commas or semicolons |
   | `replaceRegex` | squeeze runs of spaces into one |

2. [`tests/newsletter/links.bynk`](tests/newsletter/links.bynk): besides the
   examples, a property says that any topic at all comes back from its own link.
   The runner tries it with text you wouldn't think of:

   ```bynk
   for all topic: String {
   	expect topicOf(topicLink(Site, topic)) == Some(topic)
   }
   ```

If a value should always have a certain shape, give it a type with
`where Matches(…)` instead, and check it once. See
[`refined-types`](../refined-types/).

## Run it

```sh
bynk test .
```

## Read next

- [Regular expressions](https://bynk-lang.org/reference/types/#regular-expressions)
  and [`bynk.url`](https://bynk-lang.org/reference/stdlib/bynk-url/)
- Sibling projects: [`refined-types`](../refined-types/) and
  [`typed-html`](../typed-html/), for putting links on a page safely.
