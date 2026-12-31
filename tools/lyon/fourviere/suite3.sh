cd /home/claude/lyfour
M=$(for c in $(seq 179 209); do [ -f ../lyon6/out/b$c.png ] || echo -n "$c "; done); python3 passe2.py $M | tail -3
python3 loin.py p2 | tail -3; echo FIN3
