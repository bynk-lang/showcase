# Wrap a library

Event tickets carry a QR code. Drawing one is a solved problem, so this project
uses an npm library for it, behind a capability that the rest of the program
sees as ordinary Bynk.

## The idea

An **adapter** is the one kind of file where TypeScript enters a Bynk program. It
has two halves:

- **The contract**, in Bynk: a capability, the types it uses, and the npm package
  it needs.
- **The binding**, in TypeScript: a class that implements the capability by
  calling the library.

Keeping the two apart buys three things. The library's habits stop at the
binding: this one throws a string when the text is too long, and callers get a
`Result` instead. The build type-checks the binding against the contract, so the
halves can't drift apart. And because it is a capability, a handler has to name
it in `given`, and a test can stub it.

## Walkthrough

1. [`src/tickets/qr.bynk`](src/tickets/qr.bynk): the contract. `provides` has no
   body, because the binding supplies the class:

   ```bynk
   binding "./qr.binding.ts" requires { "qrcode-generator": "~2.0.4" }

   capability Qr {
   	fn draw(text: String) -> Effect[Result[Svg, QrError]]
   }

   provides Qr = QrCodeGenerator
   ```

2. [`src/tickets/qr.binding.ts`](src/tickets/qr.binding.ts): the binding. It
   imports the types generated from the contract, and makes its results with
   their constructors (`Err`, `QrError.TooLong`, `Svg.of`), never by hand:

   ```ts
   export class QrCodeGenerator implements Qr {
     async draw(text: string): Promise<Result<Svg, QrError>> {
   ```

3. [`src/tickets/door.bynk`](src/tickets/door.bynk): a route that uses it. That
   `Qr` is a wrapped library doesn't show.

4. [`tests/tickets/qr.bynk`](tests/tickets/qr.bynk): a suite on the adapter runs
   the real binding, so these cases would catch a library upgrade that changed
   something. [`tests/tickets/door.bynk`](tests/tickets/door.bynk) stubs `Qr`
   instead, and looks only at the route.
   [`tests/tickets/system.bynk`](tests/tickets/system.bynk) runs the two together
   in the Worker.

## Run it

```sh
bynk test .
bynk dev
```

The first run installs `qrcode-generator` from npm into `out/`.

## Read next

- [Wrap a library as an adapter](https://bynk-lang.org/book/guides/effects-and-capabilities/wrap-a-library/)
- [Adapters](https://bynk-lang.org/reference/adapters/)
- Sibling projects: [`capabilities-and-providers`](../capabilities-and-providers/),
  for a capability provided in Bynk, and [`serve-a-page`](../serve-a-page/), for
  other `Raw` responses.
