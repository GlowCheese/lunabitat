<script lang="ts">
	import { ratingColor } from '$lib/rating';

	let { rating }: { rating: number } = $props();
</script>

<span style:color={ratingColor(rating)}>{rating}</span>

<style>
	span {
		font-weight: 600;
	}
</style>
