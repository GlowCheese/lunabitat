import { existsSync } from 'node:fs';
import path from 'node:path';
import { env } from '$env/dynamic/private';

/** Repository root: the folder holding judge/ and problems/. The web app runs from web/. */
export const ROOT = path.resolve(env.LUNABITAT_ROOT ?? '..');
const venv = path.join(ROOT, '.venv', 'bin', 'python');
/** The Python that runs the judge: LUNABITAT_PYTHON, else the repository's .venv, else python3. */
export const PYTHON = env.LUNABITAT_PYTHON ?? (existsSync(venv) ? venv : 'python3');
export const JUDGE = path.join(ROOT, 'judge', 'judge.py');
/** Files the app keeps: pictures of submissions' sample tests (DATA/visuals/<id>/). */
export const DATA = path.resolve(env.LUNABITAT_DATA ?? path.join(ROOT, 'data'));
