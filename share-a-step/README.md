# Share a step

In a tennis club, only the committee may put up a notice or close the courts. Each
of those routes starts by asking the same question, and the answer lives in an
agent.

Asking an agent from a function is **experimental**: it carries no compatibility
promise yet.

## The idea

When several handlers start the same way, the start belongs in a function. This one
has to call an agent, and in Bynk a function's signature says what it reaches
outside itself. So the agent goes in its `given`, next to where a capability would.

A reader then knows from the first line that the function talks to `Club`. So does
the compiler: another function that calls this one has to say `given Club` too. A
handler doesn't, because it may always call the agents of its own context.

## Walkthrough

1. **`bynk.toml`** opts in:

   ```toml
   [unstable]
   allow = ["bynk.given.agents"]
   ```

2. [`src/club/courts.bynk`](src/club/courts.bynk): the shared step gives a
   `Result`, so a handler can't use the answer without looking at it:

   ```bynk
   fn committeeOnly(club: ClubId, member: MemberId) -> Effect[Result[(), Refusal]] given Club {
   	let allowed <- Club(club).isOnCommittee(member)
   	if allowed { Ok(()) } else { Err(NotOnCommittee) }
   }
   ```

   Each route then has one line for it:

   ```bynk
   let Ok(_) <- committeeOnly(club, m.identity) else { Forbidden }
   ```

3. [`tests/club/courts.bynk`](tests/club/courts.bynk): two cases call the function
   directly. Another checks that both routes ask before they change anything.

The step and what follows it are separate calls to the agent. If somebody could
leave the committee in between and that mattered, the check would belong inside the
agent's own handler.

## Run it

```sh
bynk test .
```

## Read next

- [Call an agent from a function](https://bynk-lang.org/book/guides/effects-and-capabilities/share-a-handler-step/#call-an-agent)
- Sibling projects: [`capabilities-and-providers`](../capabilities-and-providers/),
  for `given` with a capability, and
  [`actors-and-authorisation`](../actors-and-authorisation/), for a rule that the
  caller's token can answer by itself.
