import type { VercelRequest, VercelResponse } from '@vercel/node';
import { setSetting } from '../../db.js';
import { ytAuthUrl, newState, ACCOUNT_RE } from '../../yt.js';

/** The owner opens this once in the browser → Google consent → /api/youtube/callback. */
export default async function handler(req: VercelRequest, res: VercelResponse) {
  const account = String((req.query as any).account || 'main');
  if (!ACCOUNT_RE.test(account)) return res.status(400).send('bad account');
  const state = newState();
  await setSetting('yt_oauth_state', `${state}:${Date.now()}:${account}`);
  res.redirect(302, ytAuthUrl(state));
}
