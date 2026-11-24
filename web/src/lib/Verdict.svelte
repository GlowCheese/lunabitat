<script lang="ts">
	import type { Score, Verdict } from '$lib/types';

	let { verdict, failedTest, score }: { verdict: Verdict; failedTest?: number; score?: Score } = $props();

	const names: Record<Verdict, string> = {
		QUEUED: 'In queue',
		RUNNING: 'Running',
		AC: 'Accepted',
		WA: 'Wrong answer',
		TLE: 'Time limit exceeded',
		RTE: 'Runtime error',
		MLE: 'Memory limit exceeded',
		JUDGE_ERROR: 'Judge error'
	};

	let kind = $derived(
		verdict === 'AC' ? 'ok' : verdict === 'WA' ? 'bad' : verdict === 'QUEUED' || verdict === 'RUNNING' ? 'info' : 'warn'
	);
	let onTest = $derived(failedTest !== undefined && verdict !== 'AC' && verdict !== 'JUDGE_ERROR');
</script>

<span class={['verdict', kind]}>
	{names[verdict]}{#if onTest}&nbsp;on test {(failedTest ?? 0) + 1}{/if}
</span>
{#if score}
	<span class="score" title="{score.correct} of {score.total} right; each test needs {Math.round(score.need * 100)}%"
		>· {Math.floor(score.score * 100)}%</span
	>
{/if}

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
	.score {
		color: var(--muted);
	}
</style>
