import path from 'node:path';
import { env } from '$env/dynamic/private';

/** Repository root: the folder holding judge/ and problems/. The web app runs from web/. */
export const ROOT = path.resolve(env.LUNABITAT_ROOT ?? '..');
export const DATA = path.resolve(env.LUNABITAT_DATA ?? path.join(ROOT, 'data'));
export const PYTHON = env.LUNABITAT_PYTHON ?? 'python3';
export const JUDGE = path.join(ROOT, 'judge', 'judge.py');
