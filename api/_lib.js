// Shared helpers for the tips API. Needs env vars SUPABASE_URL, SUPABASE_SERVICE_KEY, ADMIN_TOKEN, TIP_SALT.
import crypto from 'node:crypto';
export const SB = process.env.SUPABASE_URL;
const KEY = process.env.SUPABASE_SERVICE_KEY;
export async function sb(path, opts = {}) {
  const r = await fetch(`${SB}/rest/v1/${path}`, {
    ...opts,
    headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json', Prefer: 'return=representation', ...(opts.headers || {}) },
  });
  const text = await r.text();
  if (!r.ok) throw new Error(`Supabase ${r.status}: ${text}`);
  return text ? JSON.parse(text) : null;
}
export function ipHash(req) {
  const ip = (req.headers['x-forwarded-for'] || '').split(',')[0].trim() || 'unknown';
  return crypto.createHash('sha256').update((process.env.TIP_SALT || 'salt') + ip).digest('hex').slice(0, 32);
}
export function isAdmin(req) {
  const h = req.headers.authorization || '';
  const t = process.env.ADMIN_TOKEN;
  if (!t || t.length < 16) return false;
  const a = Buffer.from(h.replace(/^Bearer /, '')), b = Buffer.from(t);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}
