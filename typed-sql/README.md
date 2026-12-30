# Typed SQL

A town's events listing, searched by people who type whatever they like. The SQL is
written as `sql` literals, with the values where they're used.

`sql` literals are **experimental**: they carry no compatibility promise yet.

## The idea

There are two usual ways to put a value in a statement. Placeholders are safe, but
the values sit in a list somewhere else, and the two have to be kept in step.
Interpolation reads well, but lets a visitor write part of your SQL.

A `sql` literal reads like interpolation and works like placeholders. Each `\(…)`
becomes a bound parameter. The literal's type is `Sql`, not `String`, so a
statement glued together from text can't be passed off as one.

A statement is then an ordinary value. A function can return it, and a test can look
at it without a database.

## Walkthrough

1. **`bynk.toml`** opts in:

   ```toml
   [unstable]
   allow = ["bynk.sql.typed"]
   ```

2. [`src/town/whatson.bynk`](src/town/whatson.bynk): each statement is a function
   with a name:

   ```bynk
   fn matching(town: String, words: String, since: Day) -> Sql {
   	sql"""
   		FROM events
   		WHERE town = \(town)
   			AND instr(lower(title), lower(\(words))) > 0
   			AND starts_on >= \(since)
   		ORDER BY starts_on, title
   		"""
   }
   ```

   It starts at `FROM` because `select[Event]` writes the list of columns from the
   record. The compiler also checks the statement against the tables in
   [`migrations/`](migrations/).

3. [`tests/town/whatson.bynk`](tests/town/whatson.bynk): one case reads the
   statement, and sees that what somebody typed is a parameter:

   ```bynk
   expect q.params == [Text("whitby"), Text("x'; DROP TABLE events; --"), Text("2027-01-01")]
   ```

   The others run searches against a database in memory, one of them for
   `' OR '1'='1`.

## Run it

```sh
bynk test .
```

## Read next

- [Writing SQL statements](https://bynk-lang.org/book/guides/effects-and-capabilities/write-sql-statements/)
- Sibling projects: [`sql-databases`](../sql-databases/), for the stable way with
  `?1` and a list of values, and [`postgres`](../postgres/).
