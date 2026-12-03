// Enter should submit only when it is a plain Enter press. While an IME
// (Arabic, Japanese, Chinese, Korean) composition is active, Enter confirms the
// candidate text and must not send the message. keyCode 229 covers browsers
// that report isComposing=false on the confirming keydown.
export function isPlainEnterSubmit(e: { key: string; shiftKey?: boolean; isComposing?: boolean; keyCode?: number; nativeEvent?: { isComposing?: boolean } }): boolean {
  if (e.key !== "Enter" || e.shiftKey) return false;
  if (e.isComposing || e.nativeEvent?.isComposing || e.keyCode === 229) return false;
  return true;
}

// Escape dismisses a form or panel only when it is a real Escape press. During
// an IME composition Escape just cancels the candidate list and must not also
// discard what the user is typing.
export function isEscapeDismiss(e: { key: string; isComposing?: boolean; keyCode?: number; nativeEvent?: { isComposing?: boolean } }): boolean {
  return e.key === "Escape" && !e.isComposing && !e.nativeEvent?.isComposing && e.keyCode !== 229;
}
