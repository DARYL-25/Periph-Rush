from planche import *
A=pick('N',1100,3400,190,['67a52eef']);fetch(A);sheet([view(o,'N') for o in A],'/tmp/p1.jpg')
B=pick('S',3300,5500,150,['1480ac72','a90ae4de','38662564','b05c014d','2a7998dc','30bf7cf0'],dmax=9);fetch(B);sheet([view(o,'S') for o in B],'/tmp/p2.jpg')
