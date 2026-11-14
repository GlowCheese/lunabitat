/** Codeforces-style colour for a problem rating. */
export function ratingColor(rating: number): string {
	if (rating < 1200) return 'var(--rating-gray)';
	if (rating < 1400) return 'var(--rating-green)';
	if (rating < 1600) return 'var(--rating-cyan)';
	if (rating < 1900) return 'var(--rating-blue)';
	if (rating < 2100) return 'var(--rating-violet)';
	return 'var(--rating-orange)';
}
