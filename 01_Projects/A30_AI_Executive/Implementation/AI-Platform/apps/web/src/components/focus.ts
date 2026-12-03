import { useEffect } from "react";

const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

/** Next/previous focus target for a Tab press inside a container (wraps around). */
export function nextTrapTarget(items: HTMLElement[], active: Element | null, shift: boolean): HTMLElement | null {
  if (items.length === 0) return null;
  const idx = active ? items.indexOf(active as HTMLElement) : -1;
  if (idx === -1) return shift ? items[items.length - 1] : items[0];
  if (shift && idx === 0) return items[items.length - 1];
  if (!shift && idx === items.length - 1) return items[0];
  return null;
}

/**
 * While `active`: Tab cycles inside `getRoot()`, Escape calls `onEscape`,
 * focus moves into the container, and returns to the opener on close.
 */
export function useFocusTrap(active: boolean, getRoot: () => HTMLElement | null, onEscape?: () => void, initialSelector?: string) {
  useEffect(() => {
    if (!active) return undefined;
    const opener = document.activeElement as HTMLElement | null;
    const root = getRoot();
    if (root) {
      const first = (initialSelector ? root.querySelector<HTMLElement>(initialSelector) : null) ?? root.querySelector<HTMLElement>(FOCUSABLE);
      first?.focus();
    }
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape" && onEscape) {
        event.preventDefault();
        onEscape();
        return;
      }
      if (event.key !== "Tab") return;
      const r = getRoot();
      if (!r) return;
      const items = Array.from(r.querySelectorAll<HTMLElement>(FOCUSABLE));
      const target = nextTrapTarget(items, document.activeElement, event.shiftKey);
      if (target) {
        event.preventDefault();
        target.focus();
      }
    };
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      if (opener && document.contains(opener)) opener.focus();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [active]);
}
