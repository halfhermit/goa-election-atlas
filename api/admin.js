// Admin: GET lists tips by status; POST {id, status} approves or rejects. Needs "Authorization: Bearer ADMIN_TOKEN".
import { sb, isAdmin } from './_lib.js';
export default async function handler(req, res) {
  if (!isAdmin(req)) return res.status(401).json({ error: 'Wrong admin password' });
  try {
    if (req.method === 'GET') {
      const st = ['pending', 'approved', 'rejected'].includes(req.query.status) ? req.query.status : 'pending';
      return res.status(200).json(await sb(`tips?select=id,seat_no,kind,body,source_url,name,created_at,status&status=eq.${st}&order=created_at.desc&limit=300`));
    }
    if (req.method === 'POST') {
      const b = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
      if (!Number.isInteger(b.id) || !['approved', 'rejected', 'pending'].includes(b.status)) return res.status(400).json({ error: 'Bad request' });
      const patch = { status: b.status, reviewed_at: new Date().toISOString() };
      if (typeof b.body === 'string' && b.body.trim().length >= 15) patch.body = b.body.trim().slice(0, 600);
      await sb(`tips?id=eq.${b.id}`, { method: 'PATCH', body: JSON.stringify(patch) });
      return res.status(200).json({ ok: true });
    }
    res.status(405).json({ error: 'Method not allowed' });
  } catch (e) { console.error(e); res.status(500).json({ error: 'Server error' }); }
}
