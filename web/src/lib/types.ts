/** One step of a multi-step problem (D-011); it shows once the previous one is AC. */
export type Checkpoint = {
	index: number;
	title: string;
	/** code: a solve() function; predictions: an uploaded .npy of outputs for the given inputs */
	kind: 'code' | 'predictions';
	needs: string[];
	statement: string;
	time_budget: number | null;
	entry: string;
	libraries: string[];
};

export type Problem = {
	slug: string;
	title: string;
	tier: number;
	rating: number;
	tags: string[];
	similar?: string[];
	libraries: string[];
	/** What the judging machine must offer, e.g. ['gpu'] (D-010). */
	needs: string[];
	statement: string;
	entry: string;
	checkpoints?: Checkpoint[];
};

export type ProblemSummary = Omit<Problem, 'statement' | 'checkpoints'> & {
	checkpoints?: Omit<Checkpoint, 'statement'>[];
};

export type Verdict = 'QUEUED' | 'RUNNING' | 'AC' | 'WA' | 'TLE' | 'RTE' | 'MLE' | 'JUDGE_ERROR';

/** Score of a scored problem (F-009): `correct` of `total` items; AC needs every test to reach `need`. */
export type Score = { score: number; correct: number; total: number; need: number };

export type TestResult = {
	test: number;
	verdict: string;
	time: number | null;
	mem?: number | null;
	score?: { correct: number; total: number; need: number };
};

/** One picture or block of numbers of a drawn test (judge/visual.py). */
export type Panel = { title: string; caption?: string | null; image?: string; width?: number; height?: number; text?: string };
export type VisualRow = { label: string | null; panels: Panel[] };
/** A drawn sample test; `npz` (statement samples only) is its arguments and expected output. */
export type TestVisual = { test: number; rows: VisualRow[]; npz?: string };

/** `inputs`: a predictions checkpoint's test set without answers, to download (D-011). */
export type Samples = { samples: TestVisual[]; reference: Score | null; inputs?: string };

export type Submission = {
	id: number;
	slug: string;
	created: string;
	verdict: Verdict;
	n_tests?: number;
	failed_test?: number;
	max_time?: number;
	detail?: string;
	tests?: TestResult[];
	score?: Score;
	/** The machine that judged (or is judging) it (D-010). */
	worker?: string;
	needs?: string[];
	checkpoint?: number;
	visuals?: TestVisual[];
};
