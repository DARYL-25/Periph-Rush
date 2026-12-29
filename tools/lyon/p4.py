from planche import *
from p3 import near
L=[]
for g in (1990,2085,2150,2240,2330,2400,2440,2480): L+=[('S',o) for o in near('S',g+2850+10,60,['0dece598','27b1cde3','a8ed73c5','77192844','2a7998dc','1480ac72','87de4742'])]
fetch([o for _,o in L],'sd'); print([(o['S'][0]-2850,o['t']) for _,o in L]); sheet([view(o,'S') for _,o in L],'/tmp/p2.jpg',2)
L=[]
for g in (60,130,200,265,330,400,520,560): L+=[('S',o) for o in near('S',g+2850+10,60,['ac305aa9'])]
fetch([o for _,o in L],'sd');sheet([view(o,'S') for _,o in L],'/tmp/p3.jpg',2)
