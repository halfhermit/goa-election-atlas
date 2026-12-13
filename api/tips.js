// GET /api/tips : approved tips only, public fields only.
import { sb } from './_lib.js';
export default async function handler(req, res) {
  try {
    const rows = await sb('tips?select=seat_no,kind,body,source_url,name,created_at&status=eq.approved&order=created_at.desc&limit=200');
    res.setHeader('Cache-Control', 's-maxage=60, stale-while-revalidate=300');
    res.status(200).json(rows);
  } catch (e) { console.error(e); res.status(500).json([]); }
}
