/** The models that can grade a written answer (D-012); the learner picks one per submission. */
export const GRADERS = [
	{ id: 'sonnet', label: 'Sonnet 5.5' }, // Claude Sonnet 5.5
	{ id: 'hydrogen', label: 'Hydrogen 4' } // Gemini 4 Hydrogen
] as const;

export type GraderId = (typeof GRADERS)[number]['id'];

export const DEFAULT_GRADER: GraderId = 'sonnet';

export function isGrader(x: unknown): x is GraderId {
	return GRADERS.some((g) => g.id === x);
}

/** "Sonnet 5.5" for a submission's grader id; the id itself for one this list no longer has. */
export function graderLabel(id: string | null | undefined): string | null {
	return id ? (GRADERS.find((g) => g.id === id)?.label ?? id) : null;
}
