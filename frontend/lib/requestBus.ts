const LAST_REQUEST_KEY = "resolvex:last_request_id";
const EVENT_NAME = "resolvex:new-request";

export function publishRequestId(requestId: string) {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(LAST_REQUEST_KEY, requestId);
  window.dispatchEvent(new CustomEvent(EVENT_NAME, { detail: requestId }));
}

export function getLastRequestId(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(LAST_REQUEST_KEY);
}

export function onNewRequest(callback: (requestId: string) => void): () => void {
  if (typeof window === "undefined") return () => {};
  const handler = (e: Event) => callback((e as CustomEvent<string>).detail);
  window.addEventListener(EVENT_NAME, handler);
  return () => window.removeEventListener(EVENT_NAME, handler);
}
