# Send email

A restaurant takes a booking and emails the guest to confirm it. If the email can't
be sent, the table is still theirs.

`Email` is **experimental**: it carries no compatibility promise yet.

## The idea

Sending an email is easy. Most of the work is deciding what happens around it:

- **When it fails.** `send` gives a `Result` with the reasons that a program can do
  something about. Here the booking is saved first, so a failed email is a line in
  the log and not a lost table.
- **Who it's from.** `@allowedSenders` says which addresses this mailer may use, and
  Cloudflare enforces it.
- **Who it's to.** A form that emails whatever address is typed in can be used to
  bother strangers. One rate limit is for each address typed in, and another for each
  caller. They slow that down and don't end it, so a busy form needs a challenge
  such as [Turnstile](https://developers.cloudflare.com/turnstile/) as well.
- **What it says.** The day goes into the subject, so its type accepts a date and
  nothing else.

## Walkthrough

1. **`bynk.toml`** opts in to the two experimental features:

   ```toml
   [unstable]
   allow = ["bynk.cloudflare.Email", "bynk.cloudflare.RateLimit"]
   ```

2. [`src/bistro/tables.bynk`](src/bistro/tables.bynk): the mailer and the limits
   are each one declaration:

   ```bynk
   capability Mail = Email @allowedSenders(["tables@bistro.example"])
   ```

   `confirming` builds the message as a pure function. The handler saves the
   booking, sends, and tells the guest whether to expect an email:

   ```bynk
   Ok(_) => Created(Confirmation { reference: reference, emailed: true }),
   ```

3. [`tests/bistro/tables.bynk`](tests/bistro/tables.bynk): nothing is sent in a test.
   The mailer keeps each message for the case to look at, and a stub makes it
   refuse one:

   ```bynk
   stub Mail.send(_) returns Err(DailyLimit)
   ```

   [`limits.bynk`](tests/bistro/limits.bynk) goes through the router, and shows the
   caller's limit and the check on the day.

Before a real deploy, turn on Email Sending for your domain in Cloudflare's
dashboard. `bynk deploy` checks that it's on.

## Run it

```sh
bynk test .
```

## Read next

- [Send transactional email](https://bynk-lang.org/book/guides/effects-and-capabilities/send-transactional-email/)
- Sibling projects: [`inbound-email`](../inbound-email/), for receiving it, and
  [`queues`](../queues/), for trying again later.
