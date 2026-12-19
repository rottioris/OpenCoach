// Rasteriza el icono vectorial propio para los instaladores PWA.
import {chromium} from 'playwright'
import {readFile} from 'node:fs/promises'
const browser=await chromium.launch({channel:'msedge'})
try{
 const icon=await readFile('public/icon.svg','utf8')
 for(const size of [192,512]){
 const p=await browser.newPage({viewport:{width:size,height:size}})
 await p.setContent('<style>body{margin:0}</style>'+icon)
 await p.screenshot({path:'public/icon'+size+'.png',omitBackground:true})
 }
}finally{await browser.close()}
