import type { ServerInit } from '@sveltejs/kit';
import { resumePending } from '$lib/server/submissions';

export const init: ServerInit = async () => {
	await resumePending();
};
