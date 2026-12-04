import { describe, expect, it } from "vitest";
import global from "./global.css?raw";
import tokens from "./tokens.css?raw";
import wave8 from "./wave8.css?raw";
import waveAr from "./wave-ar-mobile.css?raw";

// Android WebView 83 (Chrome 83) ignores CSS the build does not lower. esbuild lowers inset and inset-inline-*,
// but leaves the shorthands below untouched, so a rule using them silently loses its spacing on old devices.
const css: { f: string; text: string }[] = [
  { f: "global.css", text: global },
  { f: "tokens.css", text: tokens },
  { f: "wave8.css", text: wave8 },
  { f: "wave-ar-mobile.css", text: waveAr },
];

describe("old WebView CSS guard", () => {
  it("does not use padding-inline, margin-inline or padding-block shorthands (Chrome 87+)", () => {
    const bad: string[] = [];
    for (const { f, text } of css) {
      text.split("\n").forEach((line: string, i: number) => {
        if (/(^|[;{\s])(padding-inline|margin-inline|padding-block|margin-block)\s*:/.test(line)) bad.push(`${f}:${i + 1}`);
      });
    }
    expect(bad).toEqual([]);
  });

  it("pairs every 100dvh with a 100vh fallback on the line before", () => {
    const bad: string[] = [];
    for (const { f, text } of css) {
      const lines = text.split("\n");
      lines.forEach((line: string, i: number) => {
        if (/dvh/.test(line) && !/vh/.test((lines[i - 1] || "").replace(/dvh/g, ""))) bad.push(`${f}:${i + 1}`);
      });
    }
    expect(bad).toEqual([]);
  });

  it("does not use one-sided inset-inline-start/end (esbuild lowers them to a :not(:-webkit-any(:lang(..))) rule that Chrome 83 drops, so LTR loses the offset)", () => {
    const bad: string[] = [];
    for (const { f, text } of css) {
      text.split("\n").forEach((line: string, i: number) => {
        if (/inset-inline-(start|end)\s*:/.test(line.replace(/\/\*.*?\*\//g, ""))) bad.push(`${f}:${i + 1}`);
      });
    }
    expect(bad).toEqual([]);
  });
});
