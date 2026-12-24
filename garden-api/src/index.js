// 우리 반 꽃밭: 짧은 번호 풀기, 처음 쓴 시각, 환불 정지만 다룬다. 원·반 이름만 있고 아이 이름과 사진은 받지 않는다.
import PUB from './public.json';
const A={name:'ECDSA',namedCurve:'P-256'},H={name:'ECDSA',hash:'SHA-256'};
const un=s=>Uint8Array.from(atob(s.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
async function open(t){try{const [a,b]=t.split('.'),d=un(a);const k=await crypto.subtle.importKey('jwk',PUB,A,false,['verify']);return await crypto.subtle.verify(H,k,un(b),d)?JSON.parse(new TextDecoder().decode(d)):null}catch{return null}}
const J=(o,s=200)=>Response.json(o,{status:s,headers:{'cache-control':'no-store','access-control-allow-origin':'https://barotool.kr'}});
// 맞혀 보기 막기: 한 곳에서 1분에 10번까지. 서버 여러 대에 나뉘면 LIMIT 설정이 함께 막는다
const hits=new Map(),tooMany=ip=>{const t=Date.now(),a=(hits.get(ip)||[]).filter(x=>t-x<6e4);a.push(t);if(hits.size>5000)hits.clear();hits.set(ip,a);return a.length>10};
export default {async fetch(q,env){const p=new URL(q.url).pathname;if(!p.startsWith('/api/'))return env.ASSETS?env.ASSETS.fetch(q):J({},404);if(q.method!=='POST')return J({},405);
const t=await q.text();if(t.length>2000)return J({},413);let b;try{b=JSON.parse(t)}catch{return J({},400)}
if(p==='/api/stop'){const o=await open(b.s||'');if(!o||!o.stop)return J({},403);await env.KV.put('stop:'+o.stop,new Date().toISOString());return J({stopped:o.stop})}
if(p==='/api/put'){const o=await open(b.s||''),n=o&&o.put&&await open(o.put);if(!n||!n.i)return J({},403);await env.KV.put('no:'+n.i,o.put);return J({saved:n.i})}
if(p==='/api/open'){const c=String(b.c||''),ip=q.headers.get('cf-connecting-ip')||'local';if(!/^[2-9A-HJ-NP-Z]{4}-[2-9A-HJ-NP-Z]{4}$/.test(c))return J({},404);if(tooMany(ip)||(env.LIMIT&&!(await env.LIMIT.limit({key:ip})).success))return J({},429);const n=await env.KV.get('no:'+c);return n?J({n}):J({},404)}
const o=await open(b.n||'');if(!o||!o.i)return J({},403);const stop=await env.KV.get('stop:'+o.i);let first=await env.KV.get('use:'+o.i);
if(p==='/api/use'&&!stop&&!first){first=new Date().toISOString();await env.KV.put('use:'+o.i,first)}
if(p!=='/api/use'&&p!=='/api/look')return J({},404);return J({id:o.i,stop:!!stop,first})}};
