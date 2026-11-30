export interface PostHogClient {
  identify: (distinctId: string) => void;
  reset: () => void;
  capture: (event: string, properties?: Record<string, unknown>) => void;
}

declare global {
  interface Window {
    posthog?: PostHogClient;
  }
}

export function identifyUser(distinctId: string): void {
  if (distinctId) window.posthog?.identify(distinctId);
}

export function resetAnalytics(): void {
  window.posthog?.reset();
}

export function captureEvent(event: string, properties: Record<string, unknown> = {}): void {
  window.posthog?.capture(event, properties);
}
