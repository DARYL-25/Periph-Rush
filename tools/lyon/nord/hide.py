# vue avec une famille masquée
import sys,re
s=open('vqp.py').read(); k=sys.argv.pop(1)
s=s.replace("const w=(s,l,y)=>","const KK='%s';for(const[,c]of P.world.chunks)c.group.traverse(o=>{if(!o.isMesh)return;const u=o.material===P.world.mats.quai?'q':o.material===P.world.mats.imm?'i':o===c.bat?'b':o.material===c.route?'r':o.material.map&&o.userData.t?'s':'g';o.visible=!KK.includes(u)});const w=(s,l,y)=>"%k)
exec(compile(s,'v','exec'))
