cd /home/claude/lyfour
python3 -W ignore terre9.py
for z in paa pab pac pad pba pbb pbc pbd; do [ -f /home/claude/lyon9/out/$z.bin ] || python3 -W ignore loin9.py $z; done
python3 -W ignore passe2.py 322 323 324 325 326 327
echo FINI
