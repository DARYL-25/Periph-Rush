from planche import *; from p3 import near
L=[('S',o) for g in (2250,2300,2350) for o in near('S',g+2850+10,50,['27b1cde3','a8ed73c5','0dece598'])]; fetch([o for _,o in L],'hd'); sheet([view(o,'S',res='hd') for _,o in L],'/tmp/p2.jpg',2)
L=[('N',o) for g in (1060,1290,1474,1850,3183,3370) for o in near('N',g+10,30,['67a52eef'])]; fetch([o for _,o in L],'hd'); sheet([view(o,'N',res='hd',w=960,h=600) for _,o in L],'/tmp/p3.jpg',2)
