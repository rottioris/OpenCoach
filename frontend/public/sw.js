const CACHE='opencoach-__BUILD__'
const LAZY = '__LAZY__'
const urls=['./','./index.html','./app.webmanifest','./icon.svg','./icon192.png','./icon512.png',...JSON.parse(LAZY)]
const hashes='__HASHES__'
async function valid(response,url){
 if(!response?.ok)return false
 const digest=await crypto.subtle.digest('SHA-256',await response.arrayBuffer())
 return [...new Uint8Array(digest)].map(b=>b.toString(16).padStart(2,'0')).join('')===hashes[url]
}
async function verify(){
 const cache=await caches.open(CACHE),missing=[]
 for(const url of urls){
  try{
   if(await valid(await cache.match(url),url))continue
   const fresh=await fetch(url,{cache:'no-store'})
   if(await valid(fresh.clone(),url)){await cache.put(url,fresh);continue}
  }catch{}
  missing.push(url)
 }
 return missing
}
self.addEventListener('install',e=>e.waitUntil(verify().then(bad=>{if(bad.length)throw Error('Recursos incompletos')})))
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()))
self.addEventListener('message',e=>{
 if(e.data==='verify')e.waitUntil((async()=>{
   e.ports[0].postMessage(await verify())
 })())
})
self.addEventListener('fetch',e=>{
 if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return
 e.respondWith(caches.open(CACHE).then(async c=>{
   const r=await c.match(e.request,{ignoreSearch:true})
   const range=e.request.headers.get('range')
   return r?(range?slice(r,range):r):fetch(e.request)
 }))
})
async function slice(res, range) {
  const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim())
  const type = res.headers.get('content-type') || 'application/octet-stream'
  const body = await res.arrayBuffer()
  const size = body.byteLength
  let start = m && m[1] !== '' ? Number(m[1]) : NaN
  let end = m && m[2] !== '' ? Number(m[2]) : size - 1
  if (m && m[1] === '' && m[2] !== '') { start = Math.max(0, size - Number(m[2])); end = size - 1 }
  if (!m || !Number.isFinite(start)) return new Response(body, { status: 200, headers: { 'content-type': type, 'content-length': String(size), 'accept-ranges': 'bytes' } })
  if (start >= size || end < start) return new Response(null, { status: 416, headers: { 'content-range': 'bytes */' + size } })
  end = Math.min(end, size - 1)
  return new Response(body.slice(start, end + 1), {
    status: 206,
    statusText: 'Partial Content',
    headers: { 'content-type': type, 'content-length': String(end - start + 1), 'content-range': `bytes ${start}-${end}/${size}`, 'accept-ranges': 'bytes' }
  })
}
