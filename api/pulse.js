// /api/pulse  GET: all responses (issue, direction, taluka only) for the results chart.
//             POST: one response per device (voter id from the browser); a new answer replaces the old one.
import { sb, ipHash } from './_lib.js';
const ISSUES = ['Jobs and migration','Environment and land conversion','Prices and cost of living','Water and power supply','Roads and traffic','Corruption','Tourism and its impact','Goan identity and demography','Mining','Health and education','Garbage and sanitation','Other'];
const TALUKAS = ['Pernem','Bardez','Bicholim','Sattari','Tiswadi','Ponda','Mormugao','Salcete','Quepem','Sanguem','Canacona'];
const DIRS = ['yes','no','unsure'];
export default async function handler(req, res) {
  try {
    if (req.method === 'GET') {
      const rows = await sb('pulse?select=issue,direction,taluka&limit=100000');
      res.setHeader('Cache-Control', 's-maxage=120, stale-while-revalidate=600');
      return res.status(200).json(rows);
    }
    if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' });
    const b = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
    if (!ISSUES.includes(b.issue)) return res.status(400).json({ error: 'Please choose an issue.' });
    const direction = DIRS.includes(b.direction) ? b.direction : null;
    const taluka = TALUKAS.includes(b.taluka) ? b.taluka : null;
    if (!/^[0-9a-f-]{36}$/i.test(String(b.voter || ''))) return res.status(400).json({ error: 'Bad request' });
    const h = ipHash(req);
    const since = new Date(Date.now() - 86400e3).toISOString();
    const recent = await sb(`pulse?select=voter&ip_hash=eq.${h}&updated_at=gte.${since}`);
    if (recent.length >= 15 && !recent.some(r => r.voter === b.voter)) return res.status(429).json({ error: 'Too many answers from this connection today.' });
    await sb('pulse?on_conflict=voter', { method: 'POST', headers: { Prefer: 'resolution=merge-duplicates,return=minimal' },
      body: JSON.stringify({ voter: b.voter, issue: b.issue, direction, taluka, ip_hash: h, updated_at: new Date().toISOString() }) });
    res.status(200).json({ ok: true });
  } catch (e) { console.error(e); res.status(500).json({ error: 'Sorry, that did not go through.' }); }
}
