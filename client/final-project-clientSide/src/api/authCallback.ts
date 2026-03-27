// Holds a reference to the AuthContext logout function so that
// the axios interceptor (outside React) can trigger a logout.
let _onUnauthorized: (() => void) | null = null;

export function setUnauthorizedCallback(cb: () => void) {
  _onUnauthorized = cb;
}

export function triggerUnauthorized() {
  _onUnauthorized?.();
}
