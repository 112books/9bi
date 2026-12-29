import{$f as o,$o as m,$r as tn,Ab as ln,Bi as i,Br as a,Cb as e,Cr as s,Di as c,Du as l,Ei as u,Go as d,Gr as f,Gs as ee,Gu as p,Jn as t,Jo as h,Jr as g,Js as te,Ju as ne,Ko as _,Kr as re,Ks as v,Ku as y,Li as ie,Ob as ae,Oi as oe,Qr as se,Sb as ce,Sr as le,Ti as ue,Vx as b,Wo as x,Xl as de,Xn as et,Xr as tt,Xx as nt,Yn as rt,Yp as it,Yr as at,Yu as ot,Zn as st,Zr as ct,Zx as lt,ai,ap as S,bi as dt,ci,cr,di,ei,fg as an,fi as C,hr as on,ib as w,ii as T,ip as E,ki as sn,li,lr,ni,nr,oi,os,pg as dn,qc as rr,qr as ir,qu as ar,rb as D,ri,sS as sr,si as n,sr as r,ug,ui as O,ur,vi as rn,wi as ti,wr as un,xb as or,xr as ii,xv as ut,yb as er,yi as si,zr as en}from"./assets/shared-modules-KyTN4_nG.js";import{A as cn,F as ui,I as nn,L as ea,M as ta,N as na,O as ra,P as ia,R as aa,T as oa,V as sa,W as ca,d as la,f as ua,h as da,i as eo,j as to,l as no,m as ro,n as io,p as ao,r as oo,s as so,t as co,x as lo,y as uo,z as es}from"./assets/workflow-reads-D11xy17C.js";import{t as ts}from"./assets/dir-sha-Bg86fwhD.js";import{n as ns}from"./assets/managed-paths-B8aD-D8x.js";var rs=`gitlab`,is=`GitLab`,as=`https://gitlab.com/api/v4`,tr=`https://api.netlify.com`,ss=`auth`,cs=`https://gitlab.com`,ls=`oauth/authorize`,us=e=>ci(e,rs,{name:`name`,login:`username`,profileURL:`web_url`}),ds=e=>`${e}/-/user_settings/personal_access_tokens?${new URLSearchParams({name:`Sveltia CMS`,scopes:`api,read_user`})}`,{signIn:ec,signOut:tc}=n(us),nc=/(?<owner>.+)\/(?<repo>[^/]+)$/,k={...or},A=e=>e.match(nc)?.groups??{},j=e=>{let{owner:t,repo:n}=e??k;return encodeURIComponent(`${t}/${n}`)},M=(e,t)=>`/projects/${j(t)}/repository/branches/${encodeURIComponent(e)}`,rc=async(e,t)=>(await C(M(e,t)))?.commit,N=async(e,t)=>(await rc(e,t))?.id,P=e({tree:`/-/tree`,blob:`/-/blob`,commit:`/-/commit`}),ic=`
  query($fullPath: ID!) {
    project(fullPath: $fullPath) {
      userPermissions {
        pushCode
      }
    }
  }
`,ac=async()=>{let e;try{e=await w(ic)}catch(e){if(lt(e))throw e;let t=e?.cause?.status;throw ot(k,t===404?void 0:t)}return{found:!!e.project,canPush:!!e.project?.userPermissions.pushCode}},oc=async()=>{let{found:e,canPush:t}=await ac();if(!t)throw ne(k.repo,e)},sc=async()=>{await os(m(k),async e=>({canPush:(await D(M(e))).can_push}))},cc=`
  query($fullPath: ID!) {
    project(fullPath: $fullPath) {
      repository {
        rootRef
      }
    }
  }
`,lc=async()=>{let e=await w(cc);return ce(k,{found:!!e.project,branch:e.project?.repository?.rootRef,getBaseURLs:P})},uc=`
  query($fullPath: ID!, $branch: String!) {
    project(fullPath: $fullPath) {
      repository {
        tree(ref: $branch) {
          lastCommit {
            sha
            message
          }
        }
      }
    }
  }
`,dc=e=>{di.current=e,ln(k,{branch:e?m(k):k.branch,repoURL:e?void 0:_(k,x.current),getBaseURLs:P})},F=async()=>{let{repo:e,branch:t}=k,n=li(),r;if(n){let e=await w(uc,{fullPath:d(n)});dc(!!e.project&&!e.project.repository.tree?.lastCommit),r=di.current?void 0:e}if(!(r??=await(n?w(uc,{branch:m(k)}):w(uc))).project)throw p(`repository_not_found`,{repo:e});let{lastCommit:i}=r.project.repository.tree??{};if(!i)throw p(`branch_not_found`,{repo:e,branch:t});let{sha:a,message:o}=i;return{hash:a,message:o}},el=async()=>st(async e=>(await D(`/projects/${j()}/repository/branches?per_page=${et}&page=${e}`)).map(({name:e})=>e)),I=async(e,t,n={})=>{let r;try{r=await w(t,{...n,paths:e})}catch(r){if(e.length===1)throw r;let i=Math.ceil(e.length/2),a=await I(e.slice(0,i),t,n),o=await I(e.slice(i),t,n);return[...a,...o]}return r.project.repository.blobs.nodes},L=async(e,t,n={})=>{if(!e.length)return[];let{isSelfHosted:r=!1}=k,i=r?20:100,a=r?2:4;return(await E(ut(e,i),e=>I(e,t,n),{concurrency:a})).flat()},tl=`
  query($fullPath: ID!, $branch: String!, $paths: [String!]!) {
    project(fullPath: $fullPath) {
      repository {
        blobs(ref: $branch, paths: $paths) {
          nodes {
            path
            oid
          }
        }
      }
    }
  }
`,nl=async(e,t,n={})=>{let r=await L(e,t,n);return Object.fromEntries(r.map(e=>[e.path,e]))},rl=({projectId:e,path:t,ref:n,lfs:r=!1})=>`/projects/${e}/repository/files/${encodeURIComponent(t)}/raw?${r?`lfs=true&`:``}ref=${encodeURIComponent(n)}`,il=async(e,{ref:t,projectId:n=j()})=>{let r=Object.entries(e).filter(([,{size:e,rawTextBlob:t}])=>typeof t==`string`&&t.length<Number(e??0)&&ug(t)<Number(e));await E(r,async([e,r])=>{r.rawTextBlob=await D(rl({projectId:n,path:e,ref:t}),{responseType:`text`})})},al=100,R={base:void 0,fork:void 0},ol=()=>f(`gitlab`),z=()=>at(k),B=e=>ir(k,e),sl=async()=>{let{owner:e,repo:t}=k,{found:n,canPush:r}=await ac();if(!n)throw ar(`${e}/${t}`);return{canWrite:r}},cl=async()=>{let{owner:e,repo:t}=k,n;try{n=await D(`/projects/${j()}`)}catch(n){throw lt(n)?n:y(`Failed to read the repository.`,`open_authoring.permission_check_failed`,{repo:`${e}/${t}`})}let{id:r,forking_access_level:i}=n;return R.base=r,{allowForking:i!==`disabled`}},ll=async()=>{let{repo:e}=k,t=b.account?.login,n=await C(`/projects/${j({owner:t,repo:e})}`);if(n&&ae(n.forked_from_project?.path_with_namespace,k)&&n.namespace?.kind===`user`&&n.namespace?.full_path===t)return R.fork=n.id,A(n.path_with_namespace)},ul=async()=>{let e=b.account?.login,t=(await D(`/projects/${j()}/forks?owned=true&per_page=${al}`)).find(({namespace:t})=>t?.kind===`user`&&t?.full_path===e);if(t)return R.fork=t.id,A(t.path_with_namespace)},dl=async()=>await ll()??ul(),eu=[`none`,`finished`],tu=async(e,t)=>{await re({repoPath:`${e.owner}/${e.repo}`,attemptsLeft:t,checkFork:async()=>{let t;try{({import_status:t}=await D(`/projects/${j(e)}`))}catch{return`pending`}return t===void 0||eu.includes(t)?`ready`:t===`failed`?`failed`:`pending`}})},nu=async()=>{let e=b.account?.login;try{return await D(`/projects/${j({owner:e,repo:k.repo})}`),!0}catch{return!1}},ru=async()=>{let{owner:e,repo:t}=k,n=`/projects/${j()}/fork`,r=`${e.replaceAll(`/`,`-`)}-${t}`,i=await ta({repoPath:`${e}/${t}`,requestFork:()=>D(n,{method:`POST`}),requestRenamedFork:()=>D(n,{method:`POST`,body:{name:r,path:r}}),conflictStatuses:[400,409],isNameTaken:nu}),a=A(i.path_with_namespace);return R.fork=i.id,await tu(a),a},iu=async()=>{let e=!1;await ct({repository:k,fetchAccess:sl,fetchFork:async()=>{let[t,n]=await Promise.all([cl(),dl()]);return{allowForking:e}=t,n},fetchForkingAllowed:()=>e,createFork:ru})},au=async()=>{R.base=void 0,R.fork=void 0,await tt(iu)},ou=67108864,su=new Set,cu=2e3,lu=`
  query($fullPath: ID!, $branch: String!, $paths: [String!]!) {
    project(fullPath: $fullPath) {
      repository {
        blobs(ref: $branch, paths: $paths) {
          nodes {
            path
            oid
            lfsOid
          }
        }
      }
    }
  }
`,V=e=>e!==void 0&&typeof e!=`string`,uu=async(e,{ref:t,repoPath:n})=>{let{owner:r,repo:i}=n??k,a=await L([...new Set(e.map(({path:e})=>e))],lu,{fullPath:`${r}/${i}`,branch:t}),s=new Map(a.map(e=>[e.path,e])),c=await E(e,async({path:e,data:t})=>{let n=s.get(e);return!n||t===void 0?!1:n.oid===await dn(t)||V(t)&&!!n.lfsOid&&n.lfsOid===await ee(t,{algorithm:`SHA-256`})},{concurrency:o});return{matched:new Set(e.filter((e,t)=>c[t]).map(({path:e})=>e)),existing:new Set(s.keys())}},du=async({ex:e,branch:t,repoPath:n,previousHead:r,actions:i,additions:a,recheck:o=!0})=>{let s=T(e)&&o;if(!r||ai(e,[422]))return{};let c=new Map(a.map(({path:e,data:t})=>[e,t])),l=new Map;if(i.forEach(({action:e,file_path:t,previous_path:n,content:r})=>{e===`delete`?l.set(t,{state:`removed`}):e===`move`?(l.set(n,{state:`removed`}),l.set(t,r===void 0?{state:`present`}:{state:`written`,data:r})):l.set(t,{state:`written`,data:c.get(t)})}),!l.size)return{};let{commit:u,error:d}=await cr(async()=>{try{return{commit:await rc(t,n)}}catch(e){return{error:e}}},e=>!e.error&&e.commit?.id!==r,{attempts:s?4:1,interval:cu});if(d)return{};let f=u?.id??null;if(!f||f===r)return{head:f};try{let{matched:e,existing:t}=await uu([...l].map(([e,{state:t,data:n}])=>({path:e,data:t===`written`?n:void 0})),{ref:f,repoPath:n});return[...l].every(([n,{state:r}])=>r===`written`?e.has(n):t.has(n)===(r===`present`))?{head:f,commit:{id:f,committed_date:u?.committed_date,parent_ids:u?.parent_ids}}:{head:f}}catch{return{head:f}}},ed=async({changes:e,landed:t,lastCommit:n})=>{let r=[],i=[],a=[];e.forEach(e=>{e.action===`delete`?i.push(e.path):e.action===`move`?a.push(e):r.push(e)});let o=r.map(({path:e,data:t=``},n)=>se({index:n,path:e,data:t},{encodeText:!1})),{queue:s,addedAgain:c}=ri(o,new Set([...i,...a.map(({previousPath:e})=>e)]));return{queue:s,addedAgain:c,getWriteActions:({index:e,contents:i})=>{let{action:a,path:o,data:s}=r[e],c=V(s)?`base64`:`text`,l={action:`create`,content:i,encoding:c,file_path:o};return t.has(o)?[{action:`delete`,file_path:o},l]:a===`update`?V(s)?[{action:`delete`,file_path:o,...n},l]:[{action:a,content:i,encoding:c,file_path:o,...n}]:[l]},lastActions:[...i.map(e=>({action:`delete`,file_path:e,...n})),...a.map(({path:e,previousPath:t,data:r})=>({action:`move`,...typeof r==`string`?{content:r,encoding:`text`}:{},file_path:e,previous_path:t,...n}))]}},td=async({changes:e,landed:t,head:n,repoPath:r})=>{let i=e.filter(({action:e,path:n})=>(e===`create`||e===`update`)&&t.has(n));if(!i.length||!n)return new Set;try{return(await uu(i,{ref:n,repoPath:r})).matched}catch{return new Set}},nd=async(e,t)=>{let{id:n,committed_date:r}=await D(`/projects/${j(t)}/repository/commits/${e}`);return{id:n,committed_date:r}},H=async(e,t)=>{a(t,k);let n=t.branch?void 0:li(),r=t.branch?x.current:n,i=t.branch?B(t.branch):n,o=i?.branch??k.branch,{commitAuthor:s}=b.account??{},c=(t.branch?t.headOid:en.current)||void 0,l=c?{last_commit_id:c}:{},d=t.branch?new Set:su,f=await td({changes:e,landed:d,head:c,repoPath:i}),{queue:ee,addedAgain:p,getWriteActions:h,lastActions:g}=await ed({changes:e.filter(({path:e})=>!f.has(e)),landed:d,lastCommit:l}),te=`/projects/${j(i)}/repository/commits`,ne=sn(u(e,t)),_=t.startBranch??(n&&!await N(o,n)?m(k):void 0),re=r?{start_project:R.base}:{},v=tn({expectedHead:t.branch?void 0:c,startHead:n&&_?void 0:c,fetchBranchHead:()=>N(o,i),fetchLastCommit:F,isRefusal:e=>e?.cause?.status===400&&!T(e)}),y,ie=await ni({queue:ee,payloadSize:ou,commitGroup:async({group:e,isLast:t,commitCount:n})=>{let{previousHead:r}=v;v.startCommit();let a=[...e,...t?p:[]],c=await ei(a,{encodeText:!1}),l=[...c.slice(0,e.length).flatMap(h),...t?[...g,...c.slice(e.length).flatMap(h)]:[]];if(!l.length&&r)return nd(r,i);let u={branch:o,commit_message:ne,actions:l,...s?{author_name:s.name,author_email:s.email}:{}},f;y&&({commit:f}=await du({ex:y,branch:o,repoPath:i,previousHead:r,actions:l,additions:a,recheck:!1}));try{f??=await v.sendCommit(async()=>await D(te,{method:`POST`,body:_&&!n?{...u,start_branch:_,...re}:u,retryable:!0}),e=>du({ex:e,branch:o,repoPath:i,previousHead:r,actions:l,additions:a}))}catch(e){throw T(e)&&(y=e),e}return y=void 0,v.recordCommit({sha:f.id,parentSha:f.parent_ids?.[0],commitCount:n}),t||e.forEach(({path:e})=>d.add(e)),f},isBranchUnmoved:v.isBranchUnmoved,onFailure:v.onFailure,isTemporaryFailure:e=>oi(e)||T(e)&&!!v.previousHead,serviceLabel:k.label});d.clear(),n&&dc(!1);let{id:ae,committed_date:oe}=ie,se=await E(e,async({action:e,path:t,previousSha:n,data:r})=>r===void 0?e===`move`&&n?[t,{sha:n}]:null:[t,{sha:await dn(r)}]);return{sha:ae,date:new Date(oe),parentSha:v.parentSha,files:Object.fromEntries(se.filter(e=>!!e))}},rd=new Map,id=async e=>{try{return await l(rd,e,async()=>{let{avatar_url:t}=await D(`/avatar?email=${encodeURIComponent(e)}&size=48`);return t||void 0})}catch{}},ad=async(e,t)=>{let n=g(k,t?.branch),r=t?.sha??n.branch,i=j(n),a=await c(e,e=>D(`/projects/${i}/repository/commits?ref_name=${encodeURIComponent(r??``)}&path=${encodeURIComponent(e)}&per_page=${ti}`),e=>({sha:e.id,message:e.title??``,body:oe(e.message),authorName:e.author_name,authorEmail:e.author_email,authorAvatarURL:void 0,date:new Date(e.committed_date)})),o=[...new Set(a.map(e=>e.authorEmail))].filter(e=>!!e),s=new Map;return await S(o,async e=>{s.set(e,await id(e))}),a.forEach(e=>{e.authorAvatarURL=s.get(e.authorEmail)}),a},od=100,sd=6048e5,cd={success:`ready`,pending:`pending`,running:`pending`,created:`pending`,preparing:`pending`,manual:`pending`,scheduled:`pending`,waiting_for_resource:`pending`,failed:`error`,canceled:`error`},ld={success:`ready`,created:`pending`,running:`pending`,blocked:`pending`,failed:`error`,canceled:`error`},ud=async()=>D(`/projects/${j()}/pipeline`,{method:`POST`,body:{ref:k.branch},responseType:`raw`}),dd=()=>s(k.branch,e=>M(e)),ef=async e=>{let t=new Date(Date.now()-sd).toISOString(),n=[...await D(`/projects/${j()}/deployments?order_by=updated_at&sort=desc&per_page=${od}&updated_after=${encodeURIComponent(t)}`)??[]].reverse();Object.entries(e).forEach(([e,t])=>{ii(t,n.filter(t=>t.sha===e),({status:e})=>ld[e],({environment:e,status:t,deployable:n})=>({name:e?.name??``,url:e?.external_url,source:`deployment`,waiting:t===`blocked`||n?.status===`manual`}))})},tf=async(e,t)=>{let n=await D(`/projects/${j()}/repository/commits/${encodeURIComponent(e)}/statuses?per_page=${od}`);ii(t[e],n,({status:e})=>cd[e],({name:e,status:t,target_url:n,description:r})=>({name:e??``,url:n,description:r,source:`status`,waiting:t===`manual`}))},nf=async(e,t)=>{await Promise.all([le(()=>ef(t)),S(e,e=>le(()=>tf(e,t)))])},rf=async e=>un(e,{collect:nf,selfURL:k.repoURL}),af=`tree-cache`,of=async({repository:e,roots:t,fetchTreeListing:n,cacheable:r,concurrency:i})=>{let a=rn(e,af),o=await si(a),s=new Map,c=new Map,l=new Set,u=[],d=!1,f=async({path:e,sha:t})=>t?(l.add(t),o.get(t)||(c.has(t)||c.set(t,n(e).then(e=>(r&&(e.trees.length||e.blobs.length)&&s.set(t,e),e))),c.get(t))):n(e);try{let e=t;for(;e.length;){let t=await E(e,f,{concurrency:i}),n=e;e=t.flatMap(({trees:e,blobs:t},r)=>{let{path:i}=n[r],a=an(i);return t.forEach(([e,t])=>{u.push({type:`blob`,path:`${a}${e}`,sha:t})}),e.map(([e,t])=>({path:`${a}${e}`,sha:t}))})}d=!0}finally{await dt(a,s,d?[...o.keys()].filter(e=>!l.has(e)):[])}return u},sf=`
  query($fullPath: ID!, $ref: String!, $path: String!, $cursor: String!) {
    project(fullPath: $fullPath) {
      repository {
        tree(ref: $ref, path: $path) {
          trees(after: $cursor) {
            nodes {
              name
              sha
            }
            pageInfo {
              endCursor
              hasNextPage
            }
          }
        }
      }
    }
  }
`,cf=`
  query($fullPath: ID!, $branch: String!, $paths: [String!]!) {
    project(fullPath: $fullPath) {
      repository {
        blobs(ref: $branch, paths: $paths) {
          nodes {
            path
            size
            rawTextBlob
          }
        }
      }
    }
  }
`,lf=()=>j(O(k)),U=()=>{let e=O(k);return e===k?{}:{fullPath:`${e.owner}/${e.repo}`,branch:e.branch}},uf=e=>{let t=e?.split(`,`).find(e=>/;\s*rel="next"/.test(e))?.match(/<([^>]+)>/)?.[1],n=t?URL.parse(t)?.searchParams:void 0,r=n?.get(`page_token`),i=n?.get(`page`);return r?{page_token:r}:i?{page:i}:void 0},df=async(e,t)=>{let n={trees:[],blobs:[]},r;for(;;){let i=new URLSearchParams({...e&&{path:e},ref:t,per_page:`100`,pagination:`keyset`,...r}),a=await D(`/projects/${lf()}/repository/tree?${i}`,{responseType:`raw`});if(a.status===404&&!r||(await nt(a,`Failed to list the files`),(await a.json()).forEach(({type:e,name:t,id:r})=>{e===`tree`?n.trees.push([t,r]):e===`blob`&&n.blobs.push([t,r])}),!(r=uf(a.headers.get(`Link`)))))return n}},{fetchDirSHA:ep,resetDirLookups:tp}=ts(k,async(e,t)=>{let{dirname:n=``,basename:r}=it(t),i=``;for(;;){let{nodes:t=[],pageInfo:a}=(await w(sf,{ref:e,path:n,cursor:i,...U()})).project?.repository?.tree?.trees??{},o=t.find(({name:e})=>e===r)?.sha;if(o||!a?.hasNextPage)return o;i=a.endCursor}}),W=async(e,t)=>{let n=t??O(k).branch;return of({repository:k,roots:(await E(e,async e=>e?{path:e,sha:await ep(n,e)}:{path:e})).filter(({path:e,sha:t})=>!e||t),fetchTreeListing:e=>df(e,n),cacheable:!!t,concurrency:k.isSelfHosted?4:8})},np=async e=>{let t=ie(),n=ns();if(n){let{dirs:t,files:r}=n,[a,o]=await Promise.all([W(t.map(e=>i(e)),e),L(r.map(e=>i(e)),tl,{...U(),...e?{branch:e}:{}})]),s=[...a,...o.map(({path:e,oid:t})=>({type:`blob`,path:e,sha:t}))];if(s.length)return de(s)}return de(await W([t],e))},rp=({fetchingFiles:e,blobs:t})=>Object.fromEntries(e.map(({path:e,sha:n,type:r})=>{let i=t[e]?.rawTextBlob??void 0;return[e,{sha:n,size:0,text:i,meta:i===void 0&&r!==`asset`?void 0:{}}]})),ip=async(e,t)=>{let n=rt(e.length),r=e.filter(({type:e})=>e!==`asset`).map(({path:e})=>e),i;try{i=await nl(r,cf,{...U(),...t?{branch:t}:{}}),await il(i,{ref:t??O(k).branch,projectId:lf()})}finally{n()}return rp({fetchingFiles:e,blobs:i})},ap=()=>({repository:k,fetchDefaultBranchName:lc,fetchLastCommit:F,checkAccess:sr()?void 0:oc,isOpenAuthoringConfigured:ol}),op=async({lastCommit:e}={})=>{await ur({...ap(),initOpenAuthoring:au,getBaseURLs:P,checkBranchAccess:sc,lastCommit:e,fetchFileList:np,fetchFileContents:ip})},sp=async e=>{let{path:t,workflow:n}=e,r=g(k,n?.branch),{branch:i=``}=r,a=j(r);return D(rl({projectId:a,path:t,ref:i,lfs:!0}),{responseType:`blob`})},cp=(e,t,n=j())=>C(rl({projectId:n,path:e,ref:t}),{responseType:`text`}),lp=async(e,{working:t=!1}={})=>lr({...ap(),working:t,fetchText:t=>cp(e,t)}),up=async(e,t,n)=>{let r=j(g(k,n?.branch));return E(t,t=>cp(t,e,r))},dp=async e=>(await W([ie()],e)).map(({path:e})=>e),em=t(`https://status-api.hostedstatus.com/1.0/status/5b36dc6502d06804c08349f7`,({result:{status_overall:{status_code:e}}})=>e===100?`none`:[200,300,400].includes(e)?`minor`:[500,600].includes(e)?`major`:void 0),G=e=>`/projects/${j()}/merge_requests/${e}`,K={mergeRequests:100,files:100,branches:100,authoredMergeRequests:100},q=sa({regex:/^\s*(?:\[draft\]|\(draft\)|draft:)\s*/i,prefix:`Draft: `}),tm=e=>ca({login:e?.username,name:e?.name,id:e?.id}),J=(e,t)=>({number:e.iid,nodeId:String(e.id),title:q.strip(e.title),url:e.web_url,branch:e.source_branch,headSHA:e.sha,status:t,createdDate:new Date(e.created_at),updatedDate:new Date(e.updated_at),author:tm(e.author),files:[],canMerge:typeof e.user?.can_merge==`boolean`?e.user.can_merge:void 0,description:e.description??``}),nm=e=>{if(e.source_project_id!==e.target_project_id||e.target_branch!==m(k))return;let t=aa(e.labels??[]);if(t)return J(e,t)},rm=e=>({path:e.deleted_file?e.old_path:e.new_path,sha:``,size:0,deleted:!!e.deleted_file,previousPath:e.renamed_file?e.old_path:void 0}),Y=e=>{let{branch:t,...n}=B(e);return N(t,n)},im=async e=>{let{number:t,branch:n,headSHA:r}=e,i=`/projects/${j()}`,[a,o]=await Promise.all([Y(n),ro(`${G(t)}/diffs?per_page=${K.files}`,K.files)]);if(!a||a===r||e.fork){e.files=o.map(rm);return}let{diffs:s=[]}=await D(`${i}/repository/compare?from=${encodeURIComponent(m(k))}&to=${encodeURIComponent(a)}&straight=false`);Object.assign(e,{headSHA:a,files:s.map(rm)})},am=`
  query($fullPath: ID!, $branch: String!, $paths: [String!]!) {
    project(fullPath: $fullPath) {
      repository {
        blobs(ref: $branch, paths: $paths) {
          nodes {
            path
            oid
            size
            rawTextBlob
          }
        }
      }
    }
  }
`,om=`
  query($fullPath: ID!, $iids: [String!]) {
    project(fullPath: $fullPath) {
      mergeRequests(iids: $iids, first: 100) {
        nodes {
          iid
          userPermissions {
            canMerge
          }
        }
      }
    }
  }
`,sm=async e=>{let t=new Map(e.map(e=>[String(e.number),e])),n=ut([...t.keys()],K.mergeRequests);await S(n,async e=>{try{(await w(om,{iids:e})).project?.mergeRequests?.nodes.forEach(({iid:e,userPermissions:n})=>{let r=t.get(String(e));r&&typeof n?.canMerge==`boolean`&&(r.canMerge=n.canMerge)})}catch{}})},cm=async e=>{let t=io(),n=e.files.filter(n=>!n.deleted&&!t.restoreFile(e,n));if(!n.length)return;let r=z(),{owner:i,repo:a}=r,o=e.headSHA??e.branch,s=await nl(n.map(({path:e})=>e),am,{fullPath:`${i}/${a}`,branch:o});await il(s,{ref:o,projectId:j(r)}),n.forEach(n=>{let r=Object.hasOwn(s,n.path)?s[n.path]:void 0;r?Object.assign(n,{sha:r.oid,size:Number(r.size)||0,text:r.rawTextBlob??void 0}):n.deleted=!0,t.rememberFile(e,n)})},lm=(e,t)=>{let n=t?.fullPath??``,r=n.lastIndexOf(`/`);if(!(e.source_project_id===e.target_project_id||e.target_branch!==m(k)||r<1))return ia({owner:n.slice(0,r),repo:n.slice(r+1),headBranch:e.source_branch,editable:!!t?.allowCollaboration,draft:!!e.draft,labels:e.labels??[]},({status:t})=>J(e,t))},um=`
  query($fullPath: ID!, $iids: [String!]) {
    project(fullPath: $fullPath) {
      mergeRequests(iids: $iids, first: 100) {
        nodes {
          iid
          allowCollaboration
          sourceProject {
            fullPath
          }
        }
      }
    }
  }
`,dm=async()=>{let e=(await D(`/projects/${j()}/merge_requests?state=opened&order_by=updated_at&per_page=${K.mergeRequests}&target_branch=${encodeURIComponent(m(k))}`)).filter(e=>e.source_project_id!==e.target_project_id);if(!e.length)return[];let t=await w(um,{iids:e.map(({iid:e})=>String(e))}),n=new Map((t.project?.mergeRequests?.nodes??[]).map(({iid:e,allowCollaboration:t,sourceProject:n})=>[String(e),{fullPath:n?.fullPath,allowCollaboration:t}]));return e.map(e=>lm(e,n.get(String(e.iid)))).filter(Boolean)},eh=async()=>{let e=new Map,[t]=await Promise.all([ol()?dm():[],S(ea(),async t=>{(await D(`/projects/${j()}/merge_requests?state=opened&order_by=updated_at&per_page=${K.mergeRequests}&labels=${encodeURIComponent(t)}`)).forEach(t=>{let n=nm(t);n&&e.set(t.iid,n)})})]);t.forEach(t=>{e.set(t.number,t)});let n=[...e.values()].sort((e,t)=>t.updatedDate.getTime()-e.updatedDate.getTime());return await Promise.all([sm(n.filter(({fork:e})=>!e)),S(n.filter(e=>!eo(e)),async e=>{await im(e),oo()||await cm(e)})]),n},X=async e=>{await ua({branch:e,path:M(e,z()),goneStatuses:[404]})},th=async({branch:e,title:t,status:n,description:r})=>{let i=n===`draft`,a=x.current;return{...J(await D(`/projects/${j(a)}/merge_requests`,{method:`POST`,body:{title:q.format(t,i),source_branch:e,target_branch:m(k),description:r,remove_source_branch:!0,...a?{target_project_id:R.base,allow_collaboration:!0}:{labels:es(n)}}}),n),title:t,branch:e,description:r}},nh=async(e,t=e=>e.source_project_id===e.target_project_id)=>(await D(`/projects/${j()}/merge_requests?state=opened&source_branch=${encodeURIComponent(e)}&per_page=${K.mergeRequests}`)).filter(t),Z=async e=>await D(G(e.number)),rh=async(e,t)=>{let n=t((await Z(e)).description??``);return await D(G(e.number),{method:`PUT`,body:{description:n}}),n},ih=`<!-- sveltia-cms:review `,ah=[`Developer`,`Maintainer`,`Owner`],oh=30,sh=[`UNREVIEWED`,`REVIEW_STARTED`,`UNAPPROVED`,`REVIEW_FAILED`],ch=20,lh=20,uh=100,dh=`id username name avatarUrl`,eg=`
  id
  body
  url
  createdAt
  system
  internal
  maxAccessLevelOfAuthor
  author {
    ${dh}
    bot
  }
  lastEditedBy {
    username
  }
`,tg=`
  iid
  author {
    username
  }
  approvedBy {
    nodes {
      ${dh}
      bot
    }
  }
  reviewers {
    nodes {
      ${dh}
      mergeRequestInteraction {
        reviewState
      }
    }
  }
`,ng=`
  query($fullPath: ID!, $iids: [String!]) {
    project(fullPath: $fullPath) {
      visibility
      mergeRequests(iids: $iids, first: ${ch}) {
        nodes {
          ${tg}
          notes(filter: ONLY_COMMENTS, last: 30) {
            pageInfo {
              hasPreviousPage
              startCursor
            }
            nodes {
              ${eg}
            }
          }
        }
      }
    }
  }
`,rg=`
  query($fullPath: ID!, $iid: String!, $cursor: String) {
    project(fullPath: $fullPath) {
      mergeRequest(iid: $iid) {
        notes(filter: ONLY_COMMENTS, last: 100, before: $cursor) {
          pageInfo {
            hasPreviousPage
            startCursor
          }
          nodes {
            ${eg}
          }
        }
      }
    }
  }
`,ig=`
  query($fullPath: ID!, $iid: String!, $cursor: String) {
    project(fullPath: $fullPath) {
      visibility
      mergeRequest(iid: $iid) {
        ${tg}
        discussions(last: 50, before: $cursor) {
          pageInfo {
            hasPreviousPage
            startCursor
          }
          nodes {
            id
            resolvable
            resolved
            userPermissions {
              resolveNote
            }
            notes {
              nodes {
                ${eg}
                position {
                  filePath
                  newPath
                  newLine
                }
              }
            }
          }
        }
      }
    }
  }
`,ag=`
  query($fullPath: ID!, $iid: String!) {
    project(fullPath: $fullPath) {
      mergeRequest(iid: $iid) {
        allowsMultipleReviewers
        reviewers {
          nodes {
            id
          }
        }
      }
    }
  }
`,og=`
  mutation($fullPath: ID!, $iid: String!) {
    mergeRequestRequestChanges(input: { projectPath: $fullPath, iid: $iid }) {
      errors
    }
  }
`,Q=e=>e.slice(e.lastIndexOf(`/`)+1),sg=e=>{if(!e)return;let{id:t,username:n,name:r,avatarUrl:i}=e;return{login:n,name:r||n,avatarURL:i?new URL(i,k.repoURL).href:void 0,id:Number(Q(t))}},$=(e,t)=>{let{id:n,body:r,url:i,createdAt:a,maxAccessLevelOfAuthor:o,lastEditedBy:s}=e,c=sg(e.author);return{id:Q(n),author:c,trusted:!!c&&c.login===t||ah.includes(o),isBot:!!e.author?.bot,edited:!!s&&(!!e.author?.bot||s.username!==c?.login),body:r,date:new Date(a),url:i}},cg=e=>!e.system&&!e.internal,lg=e=>e.body.startsWith(ih),dr=(e,t)=>{let n=e.reviewers?.nodes??[],r=(e.approvedBy?.nodes??[]).filter(({username:t,bot:n})=>t!==e.author?.username&&!(n&&sr())),i=(e,t,n)=>({id:`${e}-${t.username}`,author:sg(t),verdict:n,trusted:!0,body:``});return{reviews:[...r.map(e=>i(`approval`,e,`approved`)),...n.filter(e=>e.mergeRequestInteraction?.reviewState===`REQUESTED_CHANGES`).map(e=>i(`changes`,e,`changes_requested`)),...t],requestedReviewers:n.filter(e=>sh.includes(e.mergeRequestInteraction?.reviewState)).map(e=>sg(e))}},dg=e=>e?.visibility?e.visibility===`public`:void 0,e_=({iid:e,notes:t})=>v(t,async t=>{let{project:n}=await w(rg,{iid:e,cursor:t});return n.mergeRequest.notes}),t_=async e=>{let t=new Map,n=e.flatMap(({number:e})=>e?[String(e)]:[]),r=async(e,n)=>{try{let r=(await e_(e)).filter(e=>cg(e)&&lg(e)).map(t=>$(t,e.author?.username));t.set(Number(e.iid),{...dr(e,r),isPublic:n})}catch{}};return await S(ut(n,ch),async e=>{try{let t=await w(ng,{iids:e}),n=t?.project?.mergeRequests?.nodes??[];await S(n,e=>r(e,dg(t.project)))}catch{}}),t},n_=async e=>{let t={},n=await te(async n=>{let r=await w(ig,{iid:e,cursor:n});if(!r?.project?.mergeRequest)throw Error(`The merge request reviews couldn’t be loaded.`);return t=r.project,t.mergeRequest.discussions},{maxPages:lh});return{mergeRequest:t.mergeRequest,discussions:n,isPublic:dg(t)}},r_=async e=>{let{mergeRequest:t,discussions:n,isPublic:r}=await n_(String(e.number)),i=t.author?.username,a=[],o=[],s=[];n.forEach(e=>{let t=e.notes.nodes.filter(cg);if(!t.length)return;let[n]=t,{position:r}=n;if(lg(n))a.push($(n,i)),t.shift();else if(!r&&!e.resolvable&&t.length===1){o.push($(n,i));return}t.length&&s.push({id:Q(e.id),path:r?.newPath??r?.filePath,line:r?.newLine??void 0,resolved:e.resolved,canReply:!0,canResolve:e.resolvable&&!!e.userPermissions?.resolveNote,comments:t.map(e=>$(e,i))})});let{reviews:c,requestedReviewers:l}=dr(t,a);return{reviews:c,comments:o,threads:s,requestedReviewers:l,isPublic:r}},i_=e=>e.replace(/^(\r*)\//gm,`$1​/`),a_=async(e,t)=>{await D(`${G(e.number)}/notes`,{method:`POST`,body:{body:i_(t)}})},o_=async e=>{let{user_has_approved:t,user_can_approve:n}=await D(`${e}/approvals`);return{hasApproved:t,canApprove:n}},s_=async e=>{let t=G(e.number);(await o_(t)).hasApproved&&await D(`${t}/unapprove`,{method:`POST`})},c_=async(e,{verdict:t,body:n})=>{let r=t===`changes_requested`;if(r&&await s_(e),await a_(e,n),r)try{await w(og,{iid:String(e.number)})}catch{}},l_=async(e,t,n)=>{await D(`${G(e.number)}/discussions/${encodeURIComponent(t)}/notes`,{method:`POST`,body:{body:i_(n)}})},u_=async(e,t,n)=>{await D(`${G(e.number)}/discussions/${encodeURIComponent(t)}`,{method:`PUT`,body:{resolved:n}})},d_=async e=>{let t=await ro(`/projects/${j()}/members/all?per_page=${uh}`,uh),n=new Map;return t.forEach(t=>{let{id:r,username:i,name:a,state:o,access_level:s,avatar_url:c}=t;o===`active`&&s>=oh&&i!==e.author?.login&&n.set(r,{login:i,name:a||i,avatarURL:c||void 0,id:r})}),[...n.values()]},e1=async(e,t,n)=>{let r=Number(t.id),i=(await w(ag,{iid:String(e.number)}))?.project?.mergeRequest;if(!r||!i)throw Error(`The reviewers couldn’t be changed.`);let a=i.reviewers.nodes.map(({id:e})=>Number(Q(e)));if(a.includes(r)===n)return;if(n&&a.length&&!i.allowsMultipleReviewers)throw Error(`This merge request can only have one reviewer, and it already has one. Remove that reviewer first.`);let o=a.filter(e=>e!==r),s=n?[...o,r]:o,{reviewers:c=[]}=await D(G(e.number),{method:`PUT`,body:{reviewer_ids:s.length?s:[0]}}),l=new Set(c.map(({id:e})=>e));if(l.has(r)!==n||o.some(e=>!l.has(e)))throw Error(`GitLab didn’t change the reviewers as requested.`)},t1=async()=>{let e=on(),t=await D(`/projects/${j(z())}/repository/branches?search=${encodeURIComponent(`^${e}`)}&per_page=${K.branches}`);return nn(t.length,K.branches),t},n1=e=>e.source_project_id===R.fork&&e.target_branch===m(k),r1=e=>n1(e)&&b.account?.id!==void 0&&e.author?.id===b.account.id,i1=async e=>{let t=new Map;if(!e.length)return t;let n=new Set(e);return(await D(`/projects/${j()}/merge_requests?state=all&order_by=created_at&sort=desc&author_id=${b.account?.id}&per_page=${K.authoredMergeRequests}`)).forEach(e=>{r1(e)&&n.has(e.source_branch)&&!t.has(e.source_branch)&&t.set(e.source_branch,e)}),t},a1=(e,t)=>{let{name:n,commit:r}=e,{id:i,message:a,committed_date:o,author_name:s,author_email:c}=r??{};return na({branch:n,headSHA:i,message:a,committedDate:o,author:s&&{name:s,email:c??``}||void 0,request:t&&{merged:t.state===`merged`,open:t.state===`opened`,draft:t.draft,number:t.iid,nodeId:String(t.id),title:t.title,url:t.web_url,createdAt:t.created_at,updatedAt:t.updated_at,author:tm(t.author)},getTitle:e=>q.strip(e?.title??a??``)})},o1=async e=>{let t=m(k),{diffs:n=[]}=await D(`/projects/${j(z())}/repository/compare?from=${encodeURIComponent(t)}&to=${encodeURIComponent(e.branch)}&from_project_id=${R.base}`);e.files=n.map(rm)},s1=async()=>{let e=await t1(),t=await i1(e.map(({name:e})=>e)),n=await to(e,e=>{let n=t.get(e.name);return{branch:e.name,headSHA:e.commit?.id,merged:n?.state===`merged`,mergedHeadSHA:n?.sha}},e=>a1(e,t.get(e.name)),X);await S(n,o1);let r=n.filter(({files:e})=>e.length);return oo()||await S(r,cm),r},c1=({status:e,title:t,state:n,draft:r})=>e===`draft`?n===`opened`&&!r?{title:q.format(t,!0)}:{}:{...n===`closed`?{state_event:`reopen`}:{},...r?{title:t}:{}},l1=async(e,t)=>{Object.keys(t).length&&await D(G(e),{method:`PUT`,body:t})},u1=409,d1=async e=>cn(e,{createRequest:th,existsStatus:u1,fetchOpenRequest:async e=>(await nh(e,n1))[0],isEntryRequest:r1,getReference:e=>`!${e.iid}`,inUseMessage:`The workflow branch is in use by another merge request.`,adoptRequest:async t=>{let{branch:n,title:r,status:i}=e;return await l1(t.iid,c1({status:i,title:r,state:t.state,draft:t.draft})),{...J(t,i),title:r,branch:n}}}),e0=async e=>{let t=await Z(e);return{merged:t.state===`merged`,isEntryRequest:r1(t),getMergedSHA:async()=>t.sha,state:t.state,draft:t.draft}},t0=async({pullRequest:{number:e,title:t},status:n,state:r,draft:i})=>{await l1(e,c1({status:n,title:t,state:r,draft:i}))},n0=async(e,t)=>ui({pullRequest:e,status:t,requestKey:`number`,createRequest:d1,fetchRequest:e0,applyStatus:t0,fetchBranchHead:Y,deleteBranch:X}),r0=[`preparing`,`unchecked`,`checking`,`approvals_syncing`],i0=r,a0=[...r0,`ci_still_running`,`mergeable`],o0=r,s0=async()=>co({fetchLabelled:eh,fetchFork:s1}),c0=async(e,t)=>{let{branch:n=``}=t,r=m(k);return no({branch:n,branchExistsStatus:400,commitFromStart:()=>H(e,{...t,startBranch:r}),commitOnBranch:()=>H(e,t),findOpenPullRequest:async()=>{let[e]=await nh(n);return e?`!${e.iid}`:void 0},inUseMessage:`The workflow branch is in use by another merge request.`,deleteBranch:X})},l0=async(e,t,n)=>{let{branch:r=``}=t,i=await so({branch:r,headSHA:n.headSHA,fetchBranchHead:Y,getBranchRepository:B});try{return await H(e,{...t,headOid:i})}catch(e){if(e.cause?.status===400&&!T(e)){let e=await Y(r).catch(()=>void 0);e&&await ue(i,async()=>({hash:e}))}throw e}},u0=async(e,t)=>{if(h.current)return n0(e,t);let n=es(t),r=t===`draft`,i=q.format(e.title,r);return await D(G(e.number),{method:`PUT`,body:{title:i,add_labels:n,remove_labels:ea().filter(e=>e!==n).join(`,`)}}),{...e,status:t,updatedDate:new Date}},d0=async(e,t)=>{let n=G(e.number),{hasApproved:r,canApprove:i}=await o_(n);!r&&i!==!1&&await D(`${n}/approve`,{method:`POST`,body:{sha:e.headSHA}}),t&&await a_(e,t)},ev=async e=>lo(e,{commitToNewBranch:c0,commitToExistingBranch:l0,createPullRequest:th,updateDescription:rh}),tv=1e3,nv=async e=>{let{item:t,branchHead:n}=await(e=>cr(async()=>{let t=await Z(e),{sha:n,target_branch:r,source_project_id:i,target_project_id:a}=t;return!n||r!==m(k)||i!==a?{item:t,branchHead:void 0}:{item:t,branchHead:await Y(e.branch)??n}},({item:t,branchHead:n})=>n===void 0||n===t.sha||n!==e.headSHA,o0))(e);if(!n)return{headSHA:t.sha,onConfiguredBranches:!1,files:[],complete:!1};let r=da(e,n);if(r)return r;let{diffs:i=[]}=await D(`/projects/${j()}/repository/compare?from=${encodeURIComponent(m(k))}&to=${encodeURIComponent(n)}&straight=false`),a=t.sha===n?t.changes_count:void 0,o=a==null?void 0:`${a}`,s=o===void 0?i.length<tv:!o.endsWith(`+`)&&i.length>=Number(o);return{headSHA:n,onConfiguredBranches:!0,files:i.map(e=>({path:e.new_path,status:e.new_file?`added`:e.deleted_file?`removed`:e.renamed_file?`renamed`:`modified`,previousPath:e.renamed_file?e.old_path:void 0,mode:e.deleted_file?void 0:e.b_mode})),complete:s}},rv=async({headSHA:e,paths:t})=>{let[n,r]=await Promise.all([m(k),e].map(async e=>{let n=await L(t,tl,{branch:e});return new Map(n.map(({path:e,oid:t})=>[e,t]))}));return t.filter(e=>n.get(e)===r.get(e))},iv=async({pullRequest:e,path:t,body:n,refusal:r})=>{let{state:i,status:a}=await(e=>cr(async()=>{let{state:t,detailed_merge_status:n}=await Z(e);return{state:t,status:n}},({status:e})=>!r0.includes(e),i0))(e);if(i===`merged`)return!0;if(a===`mergeable`)return await D(t,{method:`PUT`,body:n}),!0;if(a!==`ci_still_running`)throw r;return await D(t,{method:`PUT`,body:{...n,auto_merge:!0,merge_when_pipeline_succeeds:!0}}),await(e=>oa({read:()=>Z(e),check:e=>{if(!e)return{};let{state:t,merge_when_pipeline_succeeds:n,detailed_merge_status:r}=e,i=t===`opened`&&!!n;return{merged:t===`merged`,failure:t===`locked`||i&&a0.includes(r)?void 0:`${t}, ${r}, auto-merge ${n?`on`:`off`}`,armed:i}},cancel:()=>D(`${G(e.number)}/cancel_merge_when_pipeline_succeeds`,{method:`POST`}),label:`merge request !${e.number}`}))(e),!1},av={fetchPullRequests:s0,savePullRequest:ev,updateStatus:u0,approve:d0,withdrawApproval:s_,fetchBranchHead:Y,fetchMergeState:nv,fetchUnchangedPaths:rv,publish:async e=>{ra();let t=uo(),n=`${G(e.number)}/merge`,r={squash:t,should_remove_source_branch:!0,...e.headSHA?{sha:e.headSHA}:{},...t?{squash_commit_message:e.title}:{merge_commit_message:e.title}},i=!0;try{await D(n,{method:`PUT`,body:r})}catch(t){if(t.cause?.status!==405)throw t;i=await iv({pullRequest:e,path:n,body:r,refusal:t})}i&&await X(e.branch)},discard:e=>ao(k,e,{deleteBranch:X,closeRequest:e=>D(G(e),{method:`PUT`,body:{state_event:`close`}})}),createBranch:async e=>{h.current||await D(`/projects/${j()}/repository/branches`,{method:`POST`,body:{branch:e,ref:m(k)}})},openRequest:la(th),deleteBranch:X,fetchReviewStates:t_,fetchReviewActivity:r_,submitReview:c_,addReviewComment:a_,replyToThread:l_,resolveThread:u_,fetchReviewerCandidates:d_,setReviewerRequest:e1},ov=`v1/auth/authorize`,sv={isGit:!0,name:rs,label:is,repository:k,statusDashboardURL:`https://status.gitlab.com/`,movesFilesWithoutData:!0,checkStatus:em,init:()=>{let{backend:e}=er.current??{};if(e?.name!==`gitlab`)return;let{repo:t,branch:n,auth_type:r=``,base_url:i=r===`pkce`?cs:tr,auth_endpoint:a=r===`pkce`?ls:ss,app_id:o=``,api_root:s=as,graphql_api_root:c=s.replace(/\/api\/.+$/,`/api/graphql`),include_credentials:l=!1}=e,{owner:u,repo:d}=A(t),f=`${u}/${d}`;return nr(k,{service:rs,label:is,owner:u,repo:d,branch:n,restApiRoot:s,defaultApiRoot:as,getTokenPageURL:ds,getBaseURLs:P,authRoot:i,authPath:r===`additions`?ov:a,tokenPath:`/token`,api:{clientId:o,authScope:`api`,authScheme:`Bearer`,restBaseURL:rr(s),graphqlBaseURL:rr(c),includeCredentials:l},queryVars:{fullPath:f,branch:n}}),k},signIn:ec,signOut:tc,fetchFiles:op,fetchLastCommit:F,fetchBlob:sp,fetchFilePaths:dp,fetchFileText:lp,fetchDirSHA:ep,commitChanges:H,fetchFileCommits:ad,fetchFilesAtCommit:up,triggerDeployment:ud,fetchBranchHeadSHA:dd,fetchBranches:el,fetchDefaultBranchName:lc,fetchDeployments:rf,workflow:av};export{sv as gitlab};
//# sourceMappingURL=gitlab.js.map