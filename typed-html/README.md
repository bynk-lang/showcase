# Typed HTML

A page of customer reviews, written by people nobody has vetted. The markup is
`Html`, a type of its own, so the compiler reads it, escapes each value for the
place it lands, and refuses a value it can't make safe. Typed HTML is
**experimental** in Bynk.

## The idea

`"""html` and `html"""` look alike and do different jobs:

| You write | You get | What reads the markup |
|---|---|---|
| `"""html … """` | a `String` | Your editor, which colours it |
| `html""" … """` | an `Html` | The compiler, which checks and escapes it |

The first is a language tag on an ordinary string. The second is a fragment:
the compiler tokenises it as a browser would, and works out what each `\(hole)`
sits in. A `String` in element text or a quoted attribute is escaped for that
place. The whole value of an `href` has to be an `Href`, a URL checked when
it's made. A hole in a `<script>`, an `onclick` or an unquoted attribute
doesn't compile.

## Walkthrough

[`src/reviews/page.bynk`](src/reviews/page.bynk) turns a `Review` of three
plain `String`s into markup. The website is the interesting one, because
escaping can't make `javascript:alert(1)` safe to link to. `Href.of` decides,
and the `None` case has to be handled:

```bynk
fn byline(r: Review) -> Html {
	match Href.of(r.website) {
		Some(url) => html"<a href=\"\(url)\" rel=\"nofollow\">\(r.author)</a>",
		None => Html.text(r.author),
	}
}
```

Fragments nest. `byline(r)` is already `Html`, so it goes in as it is, while
`r.body` is a `String`, so it's escaped:

```bynk
fn review(r: Review) -> Html {
	html"""
	<article class="review">
		<h2>\(byline(r))</h2>
		<p>\(r.body)</p>
	</article>
	"""
}
```

[`embeds/page.html`](embeds/page.html) is the page's shell, a real HTML file
read by a `template` and checked in the same way. Its `\(title)` and
`\(content)` are fields of `PageFields`, and `\(style)` names the stylesheet
asset.

[`src/reviews/web.bynk`](src/reviews/web.bynk) serves it with `Page`, and asks
for `csp: computed`, a Content Security Policy the compiler writes from the
markup it has read. One of its two sample reviews is hostile, so you can see
what becomes of it.

[`tests/reviews/web.bynk`](tests/reviews/web.bynk) checks the markup through
`toString()`: escaped text, a link for a web address, no link for a
`javascript:` one, and a whole page with nothing hostile in it.

## Run it

```sh
bynk test .
bynk dev                      # then open http://localhost:8787/
bynk check --unsafe-html .    # every place unchecked markup gets in: none
```

Typed HTML is experimental, so `bynk.toml` lists `"bynk.html.typed"` under
`[unstable] allow`.

## Read next

- [Understand HTML safety](https://bynk-lang.org/book/concepts/html/understand-html-safety/):
  what is guaranteed, and what isn't
- [Serve a page from an HTML file](https://bynk-lang.org/book/guides/entry-points/serve-a-page/)
- Showcase: [`serve-a-page`](../serve-a-page/) builds a page from plain strings,
  with the escaping done by hand.
