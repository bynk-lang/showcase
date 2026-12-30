# Regular expressions

A newsletter's text is read before it goes out: which issue it is, which links are
in it, which tags it was given, and how it looks as one line in an inbox.

## The idea

A regular expression describes a shape in text. In Bynk the pattern is always
written out in the code, so the compiler can read it too:

- **A mistake in a pattern is a build error**, not a surprise at run time.
- **So is a slow one.** Some patterns take far too long on the wrong input, which is
  a way for a stranger to tie up your server. The compiler refuses them.
- **Named groups are read by name.** Adding a group later doesn't change what the
  others mean.

Each method says what you want back:

| Method | Used here to |
|---|---|
| `findAllRegex` | find every link |
| `findRegexNamed` | read `Issue 12: Spring` into its parts |
| `splitRegex` | split tags on commas or semicolons |
| `matchesRegex` | keep the tags that are one word from start to end |
| `replaceRegex` | squeeze runs of spaces into one |

## Walkthrough

1. [`src/newsletter/text.bynk`](src/newsletter/text.bynk): a heading's groups have
   names, and `(?i)` at the start ignores case:

   ```bynk
   match line.findRegexNamed(r"(?i)^issue\s+(?<issue>\d+):\s*(?<title>\S.*)$") {
   ```

   The title starts with `\S`, something that isn't a space. Without it the pattern
   is one of the slow ones, and the build says so.

2. [`tests/newsletter/text.bynk`](tests/newsletter/text.bynk): the cases go for the
   edges, such as the full stop after a link, which isn't part of it.

If a value should always have a certain shape, give it a type with
`where Matches(…)` instead, and check it once. See
[`refined-types`](../refined-types/).

## Run it

```sh
bynk test .
```

## Read next

- [Regular expressions](https://bynk-lang.org/reference/types/#regular-expressions)
  in the types reference
- Sibling projects: [`refined-types`](../refined-types/) and [`urls`](../urls/), for
  links once you've found them.
