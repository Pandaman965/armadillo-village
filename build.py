"""Turns the Claude artifact page into a standalone website page.
Outside Claude there is no shared database, so this injects a small stand-in for
claude.use('db') and claude.use('user') that saves each player's village in
their own browser (localStorage). Usage: python3 build.py <artifact index.html> <out index.html>"""
import sys
src,out=sys.argv[1],sys.argv[2]
s=open(src).read()
shim=r"""<script>
/* website build: stands in for Claude's shared database with this browser's own storage */
(()=>{const K='armadillo:',subs=new Set();
const load=k=>{try{return JSON.parse(localStorage.getItem(K+k))}catch(e){return null}};
const save=(k,v)=>{try{localStorage.setItem(K+k,JSON.stringify(v))}catch(e){}};
const emit=()=>subs.forEach(f=>{try{f()}catch(e){}});
const listen=f=>{subs.add(f);setTimeout(f,0);return()=>subs.delete(f)};
const db={collection:c=>({doc:id=>({set:async v=>{const all=load(c)||{};all[id]=v;save(c,all);emit()}}),
    onSnapshot:cb=>listen(()=>{const all=load(c)||{};cb({docs:Object.entries(all).map(([id,v])=>({id,data:()=>v}))})})}),
  doc:p=>({set:async v=>{save(p,v);emit()},onSnapshot:cb=>listen(()=>{const v=load(p);cb({exists:!!v,data:()=>v})})})};
let uid=load('uid');if(!uid){uid='u'+Math.random().toString(36).slice(2,10);save('uid',uid)}
const user={id:async()=>uid,isOwner:async()=>false,me:async()=>({id:uid})};
window.claude={use:async n=>n==='db'?db:n==='user'?user:null};})();
</script>
"""
assert s.count('</head>')==1
s=s.replace('</head>',shim+'</head>')
open(out,'w').write(s)
print('built',out,len(s))
