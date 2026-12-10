/** One step of a multi-step problem (D-011), done inside an attempt (D-014). */
export type Checkpoint = {
	index: number;
	title: string;
	/** code: a solve() function; predictions: an uploaded .npy of outputs for the given inputs;
	 * text: a written answer, graded by an AI model against `rubric` (D-012); answer: numbers,
	 * vectors and matrices typed into a form (D-018) */
	kind: 'code' | 'predictions' | 'text' | 'answer';
	needs: string[];
	statement: string;
	time_budget: number | null;
	entry: string;
	libraries: string[];
	/** Pages shown once the checkpoint is AC (after.md), split at `<!-- page -->` lines. */
	after: string | null;
	/** A text checkpoint's rubric.md, shown on its submit page: the criteria the grader applies. */
	rubric?: string | null;
	/** An answer checkpoint's form, for the attempt's variant (judge.py page). */
	fields?: AnswerField[];
};

/** One field of an answer form (judge/answers.py): `shape` null when the learner types rows freely. */
export type AnswerField = {
	name: string;
	/** Markdown with LaTeX, as the problem wrote it; `labelHtml` once rendered for the page. */
	label: string;
	labelHtml?: string;
	shape: number[] | null;
	up_to: 'sign' | 'scale' | 'order' | 'span' | null;
	tolerance: number;
};

export type Problem = {
	slug: string;
	title: string;
	/** CV problems only (D-001); a problem of another subject has none (D-016). */
	tier?: number;
	/** The syllabus file its skills come from (problems/syllabus/), cv when absent. */
	subject?: string;
	rating: number;
	tags: string[];
	similar?: string[];
	/** The model that wrote the problem, and the one that reviewed it (problems/AUTHORING.md). */
	composer?: string;
	reviewer?: string;
	libraries: string[];
	/** What the judging machine must offer, e.g. ['gpu'] (D-010). */
	needs: string[];
	statement: string;
	entry: string;
	checkpoints?: Checkpoint[];
	/** How many variants the problem has (F-011); 0 when it has none. */
	variants?: number;
};

export type ProblemSummary = Omit<Problem, 'statement' | 'checkpoints'> & {
	checkpoints?: Omit<Checkpoint, 'statement' | 'after'>[];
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
	/** The attempt it belongs to, for a checkpoint of a multi-step problem (D-014). */
	attempt_id?: number;
	visuals?: TestVisual[];
	/** A text checkpoint's grade, criterion by criterion (D-012). */
	feedback?: Feedback;
	/** The model the learner picked to grade a written answer (D-012). */
	grader?: string;
	/** The variant of the problem it answers (F-011). */
	variant?: number;
};

/** The AI grader's verdict on each rubric criterion; `quote_found` is false when the quote is not in the answer. */
export type Feedback = {
	/** The model that graded it, as the provider named it. */
	model?: string;
	criteria?: { id: number; title: string; points: number; max: number; comment: string; quote: string; quote_found: boolean }[];
	/** An answer checkpoint (D-018): which fields are right, and a hint that gives nothing away. */
	fields?: { name: string; ok: boolean; message: string | null }[];
};

/** How an attempt ended (D-014): AC, the last verdict on the checkpoint where it stopped, or UNFINISHED. */
export type AttemptVerdict = Exclude<Verdict, 'QUEUED' | 'RUNNING'> | 'UNFINISHED';

/** One walk through a multi-step problem (D-014). */
export type Attempt = {
	id: number;
	slug: string;
	checkpoints: number;
	started: string;
	finished?: string;
	verdict?: AttemptVerdict;
	/** The checkpoint it stopped at, once finished. */
	stopped_at?: number;
	/** Checkpoints 0 … passed − 1 are AC. */
	passed: number;
	/** The checkpoint being worked on: the first not passed, or the last once all are. */
	current: number;
	/** A submission of this attempt is queued or being judged. */
	pending: boolean;
	/** The variant it is done on (F-011), for a problem that has variants. */
	variant?: number;
};

/** A row of a submissions list: a one-step submission, or a whole attempt (D-014). */
export type Entry = { kind: 'submission'; at: string; submission: Submission } | { kind: 'attempt'; at: string; attempt: Attempt };
