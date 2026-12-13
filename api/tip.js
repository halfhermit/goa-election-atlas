// POST /api/tip : a reader submits a tip. Stored as 'pending' until approved.
import { sb, ipHash } from './_lib.js';
const KINDS = ['candidate', 'alliance', 'correction', 'other'];
export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Use POST' });
  try {
    const b = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
    if (b.website) return res.status(200).json({ ok: true }); // honeypot: silently drop bots
    const body = String(b.body || '').trim();
    const seat = Number.isInteger(b.seat_no) ? b.seat_no : 0;
    const kind = KINDS.includes(b.kind) ? b.kind : 'other';
    let src = String(b.source_url || '').trim();
    const name = String(b.name || '').trim().slice(0, 60);
    if (body.length < 15 || body.length > 600) return res.status(400).json({ error: 'Please write between 15 and 600 characters.' });
    if (seat < 0 || seat > 40) return res.status(400).json({ error: 'Unknown seat.' });
    if (src && !/^https?:\/\/[^\s]{3,300}$/.test(src)) return res.status(400).json({ error: 'The source must be a web link starting with http.' });
    const h = ipHash(req);
    const since = new Date(Date.now() - 3600e3).toISOString();
    const recent = await sb(`tips?select=id&ip_hash=eq.${h}&created_at=gte.${since}`);
    if (recent.length >= 5) return res.status(429).json({ error: 'Too many tips from you in the last hour. Please try later.' });
    await sb('tips', { method: 'POST', body: JSON.stringify({ seat_no: seat, kind, body, source_url: src || null, name: name || null, ip_hash: h }) });
    res.status(200).json({ ok: true });
  } catch (e) {
    console.error(e);
    res.status(500).json({ error: 'Sorry, that did not go through. Please try again later.' });
  }
}
