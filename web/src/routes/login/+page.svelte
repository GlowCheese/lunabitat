<script lang="ts">
	import type { PageProps } from './$types';

	let { form }: PageProps = $props();
</script>

<svelte:head>
	<title>Log in · Lunabitat</title>
</svelte:head>

<form method="POST" class="panel">
	<h1>Log in</h1>
	<label>
		Username
		<input name="username" autocomplete="username" required value={form?.username ?? ''} />
	</label>
	<label>
		Password
		<input name="password" type="password" autocomplete="current-password" required />
	</label>
	{#if form?.message}<p class="error">{form.message}</p>{/if}
	<button>Log in</button>
</form>

<style>
	form {
		max-width: 340px;
		margin: 3rem auto;
		display: grid;
		gap: 0.8rem;
	}
	h1 {
		margin: 0;
		font-size: 1.3rem;
	}
	label {
		display: grid;
		gap: 0.2rem;
		font-size: 0.9em;
	}
	.error {
		color: var(--bad);
		margin: 0;
	}
</style>
