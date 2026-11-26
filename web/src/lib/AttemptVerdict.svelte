<script lang="ts">
	import type { Attempt } from '$lib/types';

	let { attempt }: { attempt: Attempt } = $props();

	const names: Record<string, string> = {
		WA: 'Wrong answer',
		TLE: 'Time limit exceeded',
		RTE: 'Runtime error',
		MLE: 'Memory limit exceeded',
		JUDGE_ERROR: 'Judge error'
	};

	let text = $derived.by(() => {
		const a = attempt;
		if (!a.finished) return `In progress · ${a.passed}/${a.checkpoints}`;
		if (a.verdict === 'AC') return 'Accepted';
		if (a.verdict === 'UNFINISHED') return `Unfinished · ${a.passed}/${a.checkpoints}`;
		return `${names[a.verdict ?? ''] ?? a.verdict} on checkpoint ${(a.stopped_at ?? 0) + 1}`;
	});
	let kind = $derived(
		!attempt.finished ? 'info' : attempt.verdict === 'AC' ? 'ok' : attempt.verdict === 'WA' ? 'bad' : 'warn'
	);
</script>

<span class={['verdict', kind]}>{text}</span>

<style>
	.verdict {
		font-weight: 600;
	}
	.ok {
		color: var(--ok);
	}
	.bad {
		color: var(--bad);
	}
	.warn {
		color: var(--warn);
	}
	.info {
		color: var(--info);
	}
</style>
