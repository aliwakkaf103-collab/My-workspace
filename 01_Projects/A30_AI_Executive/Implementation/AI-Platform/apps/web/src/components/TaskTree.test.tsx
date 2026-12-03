import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { TaskTreeView } from "./TaskTree";

const data = {
  children: [{ id: "c1", title: "Research", status: "completed", budget_max_usd: 0.5, cost_usd: 0.01 }],
  rollup: { child_count: 1, child_cap: 8, slots_left: 7, budget_usd: 5, allocated_usd: 0.5, spent_usd: 0.01 },
};

describe("TaskTreeView", () => {
  it("renders EN rollup and child row", () => {
    const html = renderToStaticMarkup(<TaskTreeView data={data} lang="en" />);
    expect(html).toContain("1/8");
    expect(html).toContain("Slots left: 7");
    expect(html).toContain('dir="auto">Research');
  });
  it("renders AR strings and the empty state", () => {
    expect(renderToStaticMarkup(<TaskTreeView data={data} lang="ar" />)).toContain("المهام الفرعية");
    expect(renderToStaticMarkup(<TaskTreeView data={{ ...data, children: [] }} lang="ar" />)).toContain("لا توجد مهام فرعية");
  });
});
