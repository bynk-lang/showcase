# API keys

A company sells tide times to other people's programs. A customer signs in to a
console, makes a key, and puts it in their code. When a laptop is stolen, they
end that key and the others keep working.

API keys are **experimental**: they carry no compatibility promise yet.

## The idea

Keys look simple, and there's a lot to get slightly wrong: how a key is made, what
is stored, how two are compared, and what ends up in a log. With an `ApiKey`
actor the compiler writes that part. The program decides two things: who may have
a key, and what a key may do.

- **A key is shown once.** Only a hash of it is stored, so nobody can show it
  again, and a stolen copy of the store is no use without the pepper.
- **Two actors, two doors.** `Customer` is a person at the console, and `Program` is
  their code. Neither gets in at the other's door.
- **Every key has an owner.** A handler learns which customer made the key, and
  ending a key needs its owner's name as well as its id.

## Walkthrough

1. **`bynk.toml`** opts in to the two experimental features:

   ```toml
   [unstable]
   allow = ["bynk.actor.ApiKey", "bynk.cloudflare.RateLimit"]
   ```

2. [`src/tides/api.bynk`](src/tides/api.bynk): the key's actor names the variable
   that holds the pepper, how a key starts, and how long it lasts:

   ```bynk
   auth = ApiKey(secret = "PROGRAM_KEY_PEPPER", prefix = "tides", ttl = 90.days),
   ```

   The console makes, lists and ends keys with `Program.mint`, `Program.list` and
   `Program.revoke`. The API only names the actor, and the key has been checked
   before the handler runs:

   ```bynk
   on GET("/tides/:harbour") (harbour: Harbour) -> Effect[HttpResult[Tide]] by p: Program {
   ```

   The rate limit is asked before the key is checked. Anyone can invent something
   that looks like a key, and each check costs a request to the key store.

3. [`tests/tides/api.bynk`](tests/tides/api.bynk): `by Program("acme")` makes a
   real key and sends it. `by Forged`, `by Unknown`, `by Expired` and `by Revoked`
   send keys that must be refused. Another case has one customer try to end
   another's key, and the last reaches the rate limit.

## Run it

```sh
bynk test .
```

## Read next

- [Issue API keys to your customers](https://bynk-lang.org/book/guides/actors/issue-api-keys-to-your-customers/),
  which also covers changing the pepper
- Sibling projects: [`rate-limiting`](../rate-limiting/),
  [`several-callers`](../several-callers/), for a route that takes a key or a
  sign-in, and [`actors-and-authorisation`](../actors-and-authorisation/).
