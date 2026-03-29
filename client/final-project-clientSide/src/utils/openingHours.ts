/** Half-hour slots 00:00 … 23:30 */
export const OPENING_TIME_OPTIONS: string[] = (() => {
  const out: string[] = [];
  for (let h = 0; h < 24; h++) {
    for (const m of [0, 30]) {
      out.push(`${String(h).padStart(2, '0')}:${m === 0 ? '00' : '30'}`);
    }
  }
  return out;
})();

export function minutesSinceMidnight(time: string): number {
  const [h, m] = time.split(':').map(Number);
  return h * 60 + m;
}

/** Builds the string stored on the server (max length enforced by API). */
export function formatOpeningHoursString(
  is247: boolean,
  openTime: string,
  closeTime: string,
): string {
  if (is247) return '24/7';
  return `${openTime} - ${closeTime}`;
}
