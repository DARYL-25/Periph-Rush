// paquet d'un maillage : interlacé 16 octets (pos u16x4, nor i8x4, uv u16x2), réordonné puis compressé (meshopt)
import { MeshoptEncoder as E } from 'meshoptimizer'; import fs from 'fs'; await E.ready;
const L=process.argv.slice(2);
for(let k=0;k<L.length;k+=2){const b=fs.readFileSync(L[k]),ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.length),h=new Uint32Array(ab,0,2),nv=h[0],ni=h[1],f=new Float32Array(ab.slice(8,32));let o=32;
const pos=new Uint8Array(ab,o,nv*8);o+=nv*8;const nor=new Uint8Array(ab,o,nv*4);o+=nv*4;const uv=new Uint8Array(ab,o,nv*4);o+=nv*4;const raw=ab.slice(o),idx=nv<65536?Uint32Array.from(new Uint16Array(raw)):new Uint32Array(raw);
const [remap,uniq]=E.reorderMesh(idx,true,true),V=new Uint8Array(uniq*16);for(let i=0;i<nv;i++){const j=remap[i];if(j===undefined||j===0xffffffff)continue;V.set(pos.subarray(i*8,i*8+8),j*16);V.set(nor.subarray(i*4,i*4+4),j*16+8);V.set(uv.subarray(i*4,i*4+4),j*16+12);}
const ev=E.encodeVertexBuffer(V,uniq,16),i4=uniq>65535,ei=E.encodeIndexBuffer(i4?new Uint8Array(idx.buffer):new Uint8Array(Uint16Array.from(idx).buffer),ni,i4?4:2);
const H=Buffer.alloc(40);H.writeUInt32LE(uniq,0);H.writeUInt32LE(ni,4);H.writeUInt32LE(ev.length,8);H.writeUInt32LE(ei.length,12);for(let i=0;i<6;i++)H.writeFloatLE(f[i],16+i*4);
fs.writeFileSync(L[k+1],Buffer.concat([H,Buffer.from(ev),Buffer.from(ei)]));console.log(L[k+1],b.length,'->',40+ev.length+ei.length);}
