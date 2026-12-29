import { encodeToKTX2 } from 'ktx2-encoder'; import sharp from 'sharp'; import fs from 'fs';
const imageDecoder=async(b)=>{const{data,info}=await sharp(b).ensureAlpha().raw().toBuffer({resolveWithObject:true});return{data:new Uint8Array(data),width:info.width,height:info.height}};
const [,,q,...L]=process.argv;
for(let i=0;i<L.length;i+=2){const t=Date.now(),o=await encodeToKTX2(new Uint8Array(fs.readFileSync(L[i])),{isUASTC:false,qualityLevel:+q,compressionLevel:1,generateMipmap:true,isPerceptual:true,isSetKTX2SRGBTransferFunc:true,isYFlip:false,imageDecoder});fs.writeFileSync(L[i+1],o);console.log(L[i+1],o.length,Date.now()-t)}
