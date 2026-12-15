import type { VercelRequest, VercelResponse } from '@vercel/node';
import { db, getSetting } from '../../db.js';
import { isCronAuthorized } from '../../auth.js';
import { yt, ytKey, ACCOUNT_RE } from '../../yt.js';

/** Protected: YouTube connection status + queue + video stats. GET /api/admin/youtube[?account=aiwithdevansh] */
export default async function handler(req: VercelRequest, res: VercelResponse) {
  if (!isCronAuthorized(req)) return res.status(401).json({ error: 'unauthorized' });
  const account = String((req.query as any).account || 'main');
  if (!ACCOUNT_RE.test(account)) return res.status(400).json({ error: 'bad account' });
  const out: any = { account, connected: Boolean(await getSetting(ytKey('yt_refresh_token', account))), channel: JSON.parse((await getSetting(ytKey('yt_channel', account))) || 'null') };
  const { data: q } = await db().from('yt_posts').select('slug,kind,status,scheduled_at,yt_video_id,error').eq('account', account).order('scheduled_at', { ascending: false }).limit(20);
  out.queue = q;
  const ids = (q ?? []).map((x: any) => x.yt_video_id).filter(Boolean);
  if (out.connected) {
    try {
      const ch = await yt<any>('GET', 'channels', { part: 'statistics', mine: 'true' }, undefined, account);
      out.stats = ch.items?.[0]?.statistics;
      if (ids.length) {
        const v = await yt<any>('GET', 'videos', { part: 'statistics,status', id: ids.join(',') }, undefined, account);
        out.videos = (v.items ?? []).map((x: any) => ({ id: x.id, privacy: x.status?.privacyStatus, publishAt: x.status?.publishAt, ...x.statistics }));
      }
    } catch (e: any) { out.error = e.message; }
  }
  return res.status(200).json(out);
}
