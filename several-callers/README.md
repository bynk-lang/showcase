# Several callers

A village hall keeps a diary. Members book through a website and stay signed in
with a cookie, the kiosk in the hall sends a token, and passers-by want to know
if the hall is free on Saturday. They all use the same address.

## The idea

A route's `by` clause says who may call it. When the answer is "more than one
kind of caller", list them with `|`, and `match` on which one it was:

- **The first to check out wins.** The callers are tried in the order written. A
  bad credential doesn't check out, so somebody whose cookie has expired reads the
  diary as a visitor.
  `Visitor` needs no credential, so it goes last, and the compiler refuses
  anything after it.
- **Every caller is dealt with.** The `match` has to cover the whole list, so
  adding a caller to a route shows you the code that hasn't thought about it.
- **Nobody else gets in.** If `Visitor` isn't in the list, a request with no good
  credential gets a `401`, and the handler doesn't run.

Without this you'd write one route per kind of caller, or check headers by hand
inside the handler.

## Walkthrough

1. [`src/hall/diary.bynk`](src/hall/diary.bynk): anybody may read a day, but only
   a member sees whose booking it is:

   ```bynk
   on GET("/days/:day") (day: Day) -> Effect[HttpResult[DayView]] by who: Member | Visitor {
   ```

   Booking is for members and the kiosk. The kiosk books for whoever is standing
   at it, so its arm also takes the claims of its verified token, and reads the
   member's name from there:

   ```bynk
   let member = match who {
   	Member(id) => Some(id),
   	Kiosk(_, claims) => claims.get("member").andThen((m) => MemberId.of(m).ok()),
   }
   ```

2. [`tests/hall/diary.bynk`](tests/hall/diary.bynk): a case names one caller from
   the list, with the identity and claims it carries:

   ```bynk
   by Kiosk("hall-door", TokenClaims.of(["member: ada"]))
   ```

   `by Nobody` sends no credential and `by Forged(Kiosk)` sends a bad one. Both
   are refused.

   Reading a day has no such case, because no credential is refused there. The
   compiler says so if you write one: a bad cookie is simply a visitor's request.

This project leaves out signing in, which is what gives a member the cookie.
[`signed-cookie-sessions`](../signed-cookie-sessions/) shows it.

## Run it

```sh
bynk test .
```

## Read next

- [Serve several kinds of caller from one route](https://bynk-lang.org/book/guides/actors/multiple-callers/)
- Sibling projects: [`actors-and-authorisation`](../actors-and-authorisation/),
  for one kind of caller with different rights, and [`oidc`](../oidc/), for
  tokens from an identity provider.
