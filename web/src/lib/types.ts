export type Problem = {
	slug: string;
	title: string;
	tier: number;
	rating: number;
	topics: string[];
	similar?: string[];
	libraries: string[];
	statement: string;
	entry: string;
};

export type ProblemSummary = Omit<Problem, 'statement'>;

export type Verdict = 'QUEUED' | 'RUNNING' | 'AC' | 'WA' | 'TLE' | 'RTE' | 'MLE' | 'JUDGE_ERROR';

export type TestResult = { test: number; verdict: string; time: number | null; mem?: number | null };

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
};
