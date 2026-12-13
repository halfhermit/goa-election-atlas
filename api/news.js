// GET /api/news : live election headlines from Google News RSS, cached for 30 minutes at the edge.
// Only headlines, publisher names and links are shown; nothing is copied from the articles.
const QUERIES = [
  'Goa assembly election 2027',
  'Goa 2027 polls candidate',
  'Goa Congress BJP MGP AAP Goa Forward RGP 2027',
  'Goa election ticket MLA',
];
const feed = q => `https://news.google.com/rss/search?q=${encodeURIComponent(q + ' when:30d')}&hl=en-IN&gl=IN&ceid=IN:en`;
const dec = s => s.replace(/<!\[CDATA\[(.*?)\]\]>/gs, '$1').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').trim();
const tag = (x, t) => { const m = x.match(new RegExp(`<${t}[^>]*>([\\s\\S]*?)</${t}>`)); return m ? dec(m[1]) : ''; };
const GOA = /goa|panaji|margao|mapusa|vasco|ponda|sawant|sardesai|alemao|dhavalikar|salcete|bardez/i;
export default async function handler(req, res) {
  try {
    const xmls = await Promise.all(QUERIES.map(q => fetch(feed(q), { headers: { 'User-Agent': 'Mozilla/5.0 (news reader)' } }).then(r => r.ok ? r.text() : '').catch(() => '')));
    const seen = new Set(), out = [];
    for (const x of xmls) for (const it of x.split('<item>').slice(1)) {
      let title = tag(it, 'title'); const source = tag(it, 'source');
      if (source && title.endsWith(' - ' + source)) title = title.slice(0, -(source.length + 3));
      const key = title.toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 80);
      if (!title || seen.has(key) || !GOA.test(title)) continue;
      seen.add(key);
      out.push({ title, link: tag(it, 'link'), source, date: new Date(tag(it, 'pubDate')).toISOString() });
    }
    out.sort((a, b) => b.date.localeCompare(a.date));
    res.setHeader('Cache-Control', 's-maxage=1800, stale-while-revalidate=3600');
    res.status(200).json(out.slice(0, 40));
  } catch (e) { console.error(e); res.status(200).json([]); }
}
