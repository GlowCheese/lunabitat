import adapter from '@sveltejs/adapter-node';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	preprocess: vitePreprocess(),
	// deploy/update.sh builds into a side directory and swaps it in, so a failed build
	// never touches the site that is running.
	kit: { adapter: adapter({ out: process.env.LUNABITAT_BUILD_OUT || 'build' }) }
};

export default config;
