const http=require('http');let db={};let n=0,uc=0;const OWNER='owner@x.com',users={};
const cors={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'};
const get=p=>p.reduce((o,k)=>o&&o[k],db);
function set(p,v){let o=db;for(const k of p.slice(0,-1)){o[k]=o[k]||{};o=o[k]}if(v===null)delete o[p[p.length-1]];else o[p[p.length-1]]=v}
http.createServer((req,res)=>{let b='';req.on('data',d=>b+=d);req.on('end',()=>{
const u=new URL(req.url,'http://x'),send=(c,j)=>{res.writeHead(c,{...cors,'Content-Type':'application/json'});res.end(JSON.stringify(j))};
if(req.method==='OPTIONS'){res.writeHead(204,cors);return res.end()}
if(u.pathname==='/v1/accounts:signInWithPassword'){const j=JSON.parse(b);if(j.email===OWNER&&j.password==='pw123')return send(200,{idToken:'TOK',refreshToken:'RT',expiresIn:'3600'});const us=users[j.email];if(us&&us.pw===j.password)return send(200,{idToken:'CX:'+us.uid,refreshToken:'RCX:'+us.uid,expiresIn:'3600',localId:us.uid});return send(400,{error:{message:'INVALID_LOGIN_CREDENTIALS'}})}
if(u.pathname==='/v1/accounts:signInWithIdp'){const j=JSON.parse(b);const em=j.postBody.includes('GOOD')?OWNER:j.postBody.includes('STAFF')?'staff@x.com':'evil@x.com';return send(200,{email:em,emailVerified:true,idToken:'TOK',refreshToken:'RT',expiresIn:'3600'})}
if(u.pathname==='/v1/accounts:signUp'){const j=JSON.parse(b);if(users[j.email]||j.email===OWNER)return send(400,{error:{message:'EMAIL_EXISTS'}});const uid='U'+(++uc);users[j.email]={uid,pw:j.password};return send(200,{idToken:'CX:'+uid,refreshToken:'RCX:'+uid,expiresIn:'3600',localId:uid})}
if(u.pathname==='/v1/token'){const rt=decodeURIComponent((b.split('refresh_token=')[1]||''));if(rt==='RT')return send(200,{id_token:'TOK',refresh_token:'RT',expires_in:'3600'});if(rt.startsWith('RCX:'))return send(200,{id_token:'CX:'+rt.slice(4),refresh_token:rt,expires_in:'3600',user_id:rt.slice(4)});return send(400,{error:{message:'TOKEN_EXPIRED'}})}
const p=u.pathname.replace(/^\/|\.json$/g,'').split('/').filter(Boolean),a=u.searchParams.get('auth')||'',owner=a==='TOK',cx=a.startsWith('CX:')?a.slice(3):null,m=req.method,body=b?JSON.parse(b):undefined;
if(m==='GET'){if(p[0]==='config'||p[0]==='track')return send(200,get(p)??null);if(p[0]==='orders'&&p.length>1){const v=get(p);if(owner||(cx&&v&&v.uid===cx))return send(200,v??null);return send(401,{error:'Permission denied'})}
 if(p[0]==='customers'){if(cx&&cx===p[1])return send(200,get(p)??null);return send(401,{error:'Permission denied'})}
 const ob=u.searchParams.get('orderBy'),eq=u.searchParams.get('equalTo');let o=get(p)||{};
 if(p[0]==='orders'&&!owner){if(!(cx&&ob==='"uid"'&&eq==='"'+cx+'"'))return send(401,{error:'Permission denied'});const r={};Object.entries(o).forEach(([k,v])=>{if(v.uid===cx)r[k]=v});return send(200,r)}
 if(p[0]==='requests'&&!owner)return send(401,{error:'Permission denied'});
 let keys=Object.keys(o).sort();const sa=u.searchParams.get('startAt');if(sa)keys=keys.filter(k=>k>=JSON.parse(sa));const l=u.searchParams.get('limitToLast');if(l)keys=keys.slice(-l);const r={};keys.forEach(k=>r[k]=o[k]);return send(200,r)}
if(m==='POST'&&(p[0]==='orders'||p[0]==='requests')&&p.length===1){if(p[0]==='orders'){if(!owner&&body.status!=='New')return send(401,{error:'Permission denied'});if(body.uid&&body.uid!==cx)return send(401,{error:'Permission denied'})}const k='-K'+String(++n).padStart(6,'0');set([p[0],k],body);return send(200,{name:k})}
if(p[0]==='track'&&m==='PUT'&&!owner){if(get(p))return send(401,{error:'Permission denied'});set(p,body);return send(200,body)}
if(p[0]==='customers'&&cx&&cx===p[1]&&m==='PUT'){set(p,body);return send(200,body)}
if(!owner)return send(401,{error:'Permission denied'});
if(m==='POST'){const k='-L'+String(++n).padStart(6,'0');set([...p,k],body);return send(200,{name:k})}
if(m==='PUT'){set(p,body);return send(200,body)}if(m==='PATCH'){set(p,{...(get(p)||{}),...body});return send(200,body)}if(m==='DELETE'){set(p,null);return send(200,null)}send(400,{error:'bad'})})}).listen(8099,'127.0.0.1',()=>console.log('up'));
