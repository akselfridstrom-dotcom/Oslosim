// Shared records for Oslo Simulator. One Durable Object holds everything and keeps a WebSocket open to each player.
// A browser is known by a random secret it made itself. Others only ever see a hash of it.
import { DurableObject } from 'cloudflare:workers';
import { N, FL, NF, checkLeg, checkFlight, costOf, valueOf, okPay, cleanName, okName, keyOf, cleanVia } from './check.js';
import HIDDEN from './hidden-names.json' with { type: 'json' };

const TOP = 10, KEEP = 5, NAMES = 12, MAX = 600000, PER_MINUTE = 90;
const hidden = new Set(HIDDEN.map(n => keyOf(cleanName(n))));

export default {
  async fetch(req, env) {
    const url = new URL(req.url), city = () => env.CITY.get(env.CITY.idFromName('oslo'), { locationHint: 'weur' });
    if (url.pathname === '/live') {
      if (req.headers.get('Upgrade')?.toLowerCase() !== 'websocket') return new Response('WebSocket only', { status: 426 });
      if (!env.PAGES.split(/[\s,]+/).includes(req.headers.get('Origin') || '')) return new Response('This page may not use the server', { status: 403 });
      return city().fetch(req);
    }
    if (url.pathname === '/') return Response.redirect(env.GAME, 302);
    if (url.pathname === '/status') return new Response('The Oslo Simulator server is running.\n', { headers: { 'content-type': 'text/plain; charset=utf-8' } });
    return new Response('Not found', { status: 404 });
  },
};

export class City extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.sql = ctx.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS player(id TEXT, k TEXT, n TEXT, tot REAL DEFAULT 0, kr INTEGER DEFAULT 0, at INTEGER, PRIMARY KEY(id,k)) WITHOUT ROWID;
      CREATE TABLE IF NOT EXISTS leg(id TEXT, k TEXT, i INTEGER, t REAL, m TEXT, p TEXT, at INTEGER, PRIMARY KEY(id,k,i));
      CREATE INDEX IF NOT EXISTS leg_t ON leg(i,t);`);
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong'));
  }
  rows(q, ...a) { return this.sql.exec(q, ...a).toArray(); }

  async fetch() {
    const { 0: mine, 1: theirs } = new WebSocketPair();
    this.ctx.acceptWebSocket(theirs); theirs.serializeAttachment({ id: '', w: 0, c: 0 });
    return new Response(null, { status: 101, webSocket: mine });
  }

  async webSocketMessage(ws, raw) {
    const a = ws.deserializeAttachment(), now = Date.now();
    if (now - a.w > 60000) { a.w = now; a.c = 0; }
    a.c++; ws.serializeAttachment(a);
    if (a.c > PER_MINUTE || typeof raw !== 'string' || raw.length > MAX) return ws.close(1008, 'too much');
    let q; try { q = JSON.parse(raw); } catch { return ws.close(1007, 'not JSON'); }
    if (!q || typeof q !== 'object') return;
    if (typeof q.hi === 'string') {
      if (!/^[0-9a-f]{32}$/.test(q.hi)) return ws.close(1008, 'bad key');
      const h = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(q.hi)));
      a.id = [...h.slice(0, 10)].map(b => b.toString(16).padStart(2, '0')).join(''); ws.serializeAttachment(a);
      return this.tell(ws, { id: a.id, board: this.board(a.id) });
    }
    if (!a.id) return;
    if (q.ghost) {
      const r = this.rows('SELECT t,p FROM leg WHERE id=? AND i=? AND p IS NOT NULL ORDER BY t LIMIT 1', String(q.ghost.id), q.ghost.i | 0)[0];
      return this.tell(ws, { ghost: q.ghost.q, t: r?.t ?? 0, p: r ? JSON.parse(r.p) : null });
    }
    if (q.save) {
      const no = [], changed = this.save(a.id, q.save, no);
      this.tell(ws, { saved: q.save.q, no });
      if (changed) this.everyone();
    }
  }
  webSocketClose(ws) { try { ws.close(); } catch {} }
  webSocketError() {}
  tell(ws, m) { try { ws.send(JSON.stringify(m)); } catch {} }
  everyone() {
    const top = this.top();
    for (const ws of this.ctx.getWebSockets()) { const id = ws.deserializeAttachment()?.id; if (id) this.tell(ws, { board: this.board(id, top) }); }
  }

  // one named player's new results. What cannot be right is left out and named in `no`
  save(id, s, no) {
    const n = cleanName(s.n), k = keyOf(n), now = Date.now(); if (!okName(n)) { no.push('name'); return false; }
    return this.ctx.storage.transactionSync(() => {
      const old = this.rows('SELECT tot,kr FROM player WHERE id=? AND k=?', id, k)[0];
      if (!old && this.rows('SELECT count(*) c FROM player WHERE id=?', id)[0].c >= NAMES) { no.push('too many names'); return false; }
      let ch = false;
      for (const g of Array.isArray(s.legs) ? s.legs.slice(0, N) : []) {
        const fly = g?.i >= FL, why = fly ? checkFlight(g.i - FL, g.t, g.p) : checkLeg(g?.i, g?.t, g?.p); if (why) { no.push('leg ' + ((g?.i | 0) + 1) + ': ' + why); continue; }
        const was = this.rows('SELECT t FROM leg WHERE id=? AND k=? AND i=?', id, k, g.i)[0]; const cost = fly ? costOf(g.i - FL, g.t) : g.t; if (was && was.t <= cost) continue;
        this.sql.exec('INSERT OR REPLACE INTO leg VALUES(?,?,?,?,?,?,?)', id, k, g.i, Math.round(cost * 10) / 10, cleanVia(g.m), g.i === FL + 3 ? null : JSON.stringify(g.p.map(Math.round)), now);
        // only the fastest routes are kept, the rest would never be shown
        this.sql.exec('UPDATE leg SET p=NULL WHERE i=? AND p IS NOT NULL AND t>(SELECT max(t) FROM (SELECT t FROM leg WHERE i=? ORDER BY t LIMIT ?))', g.i, g.i, KEEP); ch = true;
      }
      let tot = old?.tot || 0, kr = old?.kr || 0;
      if (typeof s.tot === 'number' && s.tot > 0 && s.tot < 360000 && (!tot || s.tot < tot)) {
        const q = this.rows('SELECT count(*) c, sum(t) s FROM leg WHERE id=? AND k=? AND i<?', id, k, N)[0];
        if (q.c === N && s.tot >= q.s - 0.6) { tot = Math.round(s.tot * 10) / 10; ch = true; } else no.push('total');
      }
      if (s.kr > kr) { if (okPay(s.kr)) { kr = s.kr; ch = true; } else no.push('shift'); }
      if (ch) this.sql.exec('INSERT INTO player VALUES(?,?,?,?,?,?) ON CONFLICT(id,k) DO UPDATE SET tot=excluded.tot,kr=excluded.kr,at=excluded.at', id, k, n, tot, kr, now);
      return ch;
    });
  }

  // everybody who is among the best at something
  top() {
    const S = new Set(), add = r => { let c = 0; for (const v of r) { if (hidden.has(v.k)) continue; S.add(v.id + ' ' + v.k); if (++c >= TOP) break; } }, lim = TOP + hidden.size;
    for (let i = 0; i < FL + NF; i++) if (i < N || i >= FL) add(this.rows('SELECT id,k FROM leg WHERE i=? ORDER BY t LIMIT ?', i, lim));
    add(this.rows('SELECT id,k FROM player WHERE tot>0 ORDER BY tot LIMIT ?', lim)); add(this.rows('SELECT id,k FROM player WHERE kr>0 ORDER BY kr DESC LIMIT ?', lim));
    return [...S].map(v => this.one(v.slice(0, 20), v.slice(21)));
  }
  one(id, k) {
    const q = this.rows('SELECT n,tot,kr FROM player WHERE id=? AND k=?', id, k)[0], l = Array(N).fill(0), m = Array(N).fill(''), fl = Array(NF).fill(0);
    for (const g of this.rows('SELECT i,t,m FROM leg WHERE id=? AND k=?', id, k)) if (g.i >= FL) fl[g.i - FL] = Math.round(valueOf(g.i - FL, g.t) * 10) / 10; else { l[g.i] = g.t; m[g.i] = g.m; }
    return { id, k, n: q.n, l, m, tot: q.tot, kr: q.kr, fl };
  }
  // the best, and always this browser's own players
  board(id, top = this.top()) {
    const out = {}; for (const v of top) if (v.id !== id) (out[v.id] ??= []).push(v);
    out[id] = this.rows('SELECT k FROM player WHERE id=?', id).map(r => this.one(id, r.k));
    for (const i in out) out[i] = out[i].map(({ id, k, ...v }) => v);
    return out;
  }
}
