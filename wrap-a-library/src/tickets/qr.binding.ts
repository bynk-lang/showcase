// The TypeScript half of the `tickets.qr` adapter.
//
// `Qr`, `QrError` and `Svg` are generated from `qr.bynk`, so if the contract
// changes and this class doesn't, the build fails here.
import qrcode from "qrcode-generator";
import type { Qr } from "./qr.js";
import { QrError, Svg } from "./qr.js";
import { Err, type Result } from "../runtime.js";

// A type number of 0 lets the library pick the smallest code that fits.
const SMALLEST_THAT_FITS = 0;

export class QrCodeGenerator implements Qr {
  async draw(text: string): Promise<Result<Svg, QrError>> {
    const code = qrcode(SMALLEST_THAT_FITS, "M");
    code.addData(text);
    try {
      code.make();
    } catch {
      // The one way `make` fails: more data than the largest code can hold.
      return Err(QrError.TooLong);
    }
    // `Svg` is a refined type, so it's made with its checked constructor, as
    // Bynk code would make it. The library always draws something, so a
    // failure here is a bug, and throwing makes it a fault.
    const svg = Svg.of(code.createSvgTag({ scalable: true }));
    if (svg.tag === "Err") {
      throw new Error("qrcode-generator drew an empty SVG");
    }
    return svg;
  }
}
