/** Failed-login throttle, in memory: enough for one small server (D-007). */
const WINDOW_MS = 15 * 60 * 1000;
const MAX_FAILURES = 10;

const failures = new Map<string, number[]>();

function recent(key: string, now: number): number[] {
	const kept = (failures.get(key) ?? []).filter((t) => now - t < WINDOW_MS);
	if (kept.length) failures.set(key, kept);
	else failures.delete(key);
	return kept;
}

/** Minutes until `key` may try again, or 0 if it is not blocked. */
export function blockedFor(key: string, now = Date.now()): number {
	const list = recent(key, now);
	if (list.length < MAX_FAILURES) return 0;
	return Math.ceil((list[0] + WINDOW_MS - now) / 60_000);
}

export function recordFailure(key: string, now = Date.now()): void {
	failures.set(key, [...recent(key, now), now]);
}

export function clearFailures(key: string): void {
	failures.delete(key);
}
