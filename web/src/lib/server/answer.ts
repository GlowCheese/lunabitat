const MAX_CODE_BYTES = 256 * 1024;
import { DEFAULT_GRADER, isGrader, type GraderId } from '$lib/graders';

const MAX_PREDICTIONS_BYTES = 64 * 1024 * 1024; // judge/judge.py MAX_PREDICTIONS_MB
const MAX_TEXT_CHARS = 20_000; // judge/grader.py MAX_ANSWER_CHARS

export type Answer = { code: string; upload?: { name: string; data: Buffer }; grader?: GraderId };

/**
 * The answer in a submit form: code (typed, or an uploaded .py) for a code checkpoint, an .npy
 * file for a predictions one (D-011), written text for a text one (D-012). A message instead
 * when it cannot be judged.
 */
export async function readAnswer(form: FormData, kind: 'code' | 'predictions' | 'text'): Promise<Answer | { message: string; code: string }> {
	const file = form.get('file');
	if (kind === 'text') {
		const text = String(form.get('code') ?? '');
		if (!text.trim()) return { message: 'The answer is empty.', code: text };
		if (text.length > MAX_TEXT_CHARS) return { message: `The answer is longer than ${MAX_TEXT_CHARS.toLocaleString('en')} characters.`, code: text };
		const grader = form.get('grader') ?? DEFAULT_GRADER;
		if (!isGrader(grader)) return { message: 'Pick a model to grade the answer.', code: text };
		return { code: text, grader };
	}
	if (kind === 'predictions') {
		if (!(file instanceof File) || file.size === 0) return { message: 'Choose an .npy file of predictions.', code: '' };
		if (file.size > MAX_PREDICTIONS_BYTES) return { message: 'The file is larger than 64 MB.', code: '' };
		const data = Buffer.from(await file.arrayBuffer());
		if (data.subarray(0, 6).toString('latin1') !== '\x93NUMPY') {
			return { message: 'This is not an .npy file: save it with np.save("predictions.npy", predictions).', code: '' };
		}
		return { code: '', upload: { name: file.name, data } };
	}
	let code = String(form.get('code') ?? '');
	if (file instanceof File && file.size > 0) code = await file.text();
	if (!code.trim()) return { message: 'The solution is empty.', code };
	if (new TextEncoder().encode(code).length > MAX_CODE_BYTES) return { message: 'The solution is larger than 256 KB.', code };
	return { code };
}
