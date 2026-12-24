// node specs/fetch.mjs     Download the 24 test specifications (about 6 MB) into specs/pdf.
import { existsSync, mkdirSync, writeFileSync } from "node:fs";

const SECTIONS = ["01 45 00", "03 30 00", "05 12 00", "07 52 00", "07 84 00", "08 71 00", "09 51 00", "09 90 00", "21 13 13", "22 00 00", "23 05 93", "23 09 00", "23 64 26", "23 65 00",
  "26 20 00", "26 23 00", "26 32 15", "26 33 53", "26 41 00", "27 10 00", "28 10 05", "28 31 76", "31 00 00", "32 13 13.06"];
mkdirSync("specs/pdf", { recursive: true });
let failed = 0;
for (const s of SECTIONS) {
  const file = `specs/pdf/${s}.pdf`; if (existsSync(file)) continue;
  const r = await fetch(`https://www.wbdg.org/FFC/DOD/UFGS/UFGS%20${encodeURIComponent(s)}.pdf`), body = Buffer.from(await r.arrayBuffer());
  if (r.ok && body.subarray(0, 5).toString() === "%PDF-") { writeFileSync(file, body); console.log(file, body.length); } else { failed++; console.error(`${s}: ${r.status}, not a PDF`); }
}
// The specifications are revised now and then, so a later download can differ from the one the results came from.
process.exitCode = failed ? 1 : 0;
