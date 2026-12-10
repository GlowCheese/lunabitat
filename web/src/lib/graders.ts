/** The models that can grade a written answer (D-012); the learner picks one per submission. */
export const GRADERS = [
	{ id: 'sonnet', label: 'Claude Sonnet 5.5' },
	{ id: 'hydrogen', label: 'Gemini 4 Hydrogen' }
] as const;

export type GraderId = (typeof GRADERS)[number]['id'];

export const DEFAULT_GRADER: GraderId = 'sonnet';

export function isGrader(x: unknown): x is GraderId {
	return GRADERS.some((g) => g.id === x);
}
