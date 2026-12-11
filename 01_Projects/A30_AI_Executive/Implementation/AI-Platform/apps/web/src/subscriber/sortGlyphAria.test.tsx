// @vitest-environment jsdom
import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { act, renderHook } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { SortableTh, useTableControls } from "./tableControls";

const rows = [{ name: "a", n: 1 }];

function renderTh(clicks: number) {
  const { result } = renderHook(() => useTableControls(rows, { n: (r) => r.n }));
  for (let i = 0; i < clicks; i++) act(() => result.current.toggleSort("n"));
  return renderToStaticMarkup(<SortableTh label="N" col="n" controls={result.current} />);
}

describe("SortableTh sort glyph", () => {
  it("marks the arrow glyph aria-hidden so screen readers rely on aria-sort", () => {
    const asc = renderTh(1);
    expect(asc).toContain('aria-sort="ascending"');
    expect(asc).toContain('<span aria-hidden="true"> ▲</span>');
    const desc = renderTh(2);
    expect(desc).toContain('aria-sort="descending"');
    expect(desc).toContain('<span aria-hidden="true"> ▼</span>');
  });

  it("shows no glyph when the column is not sorted", () => {
    const html = renderTh(0);
    expect(html).toContain('aria-sort="none"');
    expect(html).not.toContain("▲");
    expect(html).not.toContain("aria-hidden");
  });
});
