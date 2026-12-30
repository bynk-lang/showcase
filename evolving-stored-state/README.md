# Evolving stored state

A shop's loyalty cards have been live for two releases, and customers' cards are
stored. This project changes what a card keeps, without losing what is already
there: a computed field, a dropped field, a rename, and a whole agent withdrawn.

## The idea

An agent's `store` fields are data that outlives the code. So each build records
the shape of every agent in `bynk.schema.lock`, and refuses a change that would
lose or misread what an earlier release stored. You then say what should happen:

- **`replaces`** for a rename. The value and its type stay the same, so naming
  the old field is all it takes.
- **`migrate from N`** for anything more. The step reads the old record and
  writes today's fields. It's pure, with no capabilities and no effects.
- **`drop`** inside a step, for a field whose data should go.
- **`removed agent`** for an agent whose data should go.

Nothing is rewritten at deploy time. A card is migrated when it is next loaded,
and stored in the new shape at its next write, so there is no downtime and no
script to run. Adding a field needs none of this: old records read it as its zero
or its initialiser.

## Walkthrough

1. [`src/cards/loyalty.bynk`](src/cards/loyalty.bynk): the cards as they are at
   release 3. `CardV1` declares the version 1 fields that the step reads, and the
   build checks them against the lock:

   ```bynk
   store holder: Cell[String] replaces owner
   store spentPence: Cell[Int]

   migrate from 1 (old: CardV1) {
   	holder := old.owner
   	spentPence := old.spentPounds * 100
   	drop promoCode
   }
   ```

   Every change has to be accounted for. Leave out the `drop`, or stop reading
   `old.owner`, and the build says which field would be lost.

2. [`bynk.schema.lock`](bynk.schema.lock): the shapes of versions 1, 2 and 3.
   `bynk build` writes it, and it's committed with the source. The other showcase
   projects ignore theirs, because they have no history to keep.

3. [`tests/cards/loyalty.bynk`](tests/cards/loyalty.bynk): each case starts from
   a card that an earlier release stored:

   ```bynk
   seed Card("c-1") at 1 { owner: "ada", spentPounds: 25, promoCode: "SPRING" }
   let holder <- Card("c-1").holder()
   ```

   `seed … at 1` is checked against version 1 in the lock, so a test can't invent
   a record that was never stored. The last case is a rollback: a card written by
   a newer release makes this one fault, and is left as it was.

## Run it

```sh
bynk test .
```

`bynk migrate status` shows which versions each step covers, and when a step can
be deleted.

## Read next

- [Change stored state safely](https://bynk-lang.org/book/guides/agents-and-state/stateful-agent/#change-stored-state-safely)
- [Rename a field safely](https://bynk-lang.org/book/guides/type-system/rename-a-field-safely/)
- [Agents](https://bynk-lang.org/reference/agents/)
- Sibling projects: [`evolving-a-contract`](../evolving-a-contract/), for changing
  what one context asks of another, and [`storage-and-queries`](../storage-and-queries/)
  for the kinds of storage.
