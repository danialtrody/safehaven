import type { PledgeStatus } from '../types';

/** UI label for pledge status; API and types still use `FULFILLED`. */
export function pledgeStatusLabel(status: PledgeStatus): string {
  return status === 'FULFILLED' ? 'CONFIRMED' : status;
}
