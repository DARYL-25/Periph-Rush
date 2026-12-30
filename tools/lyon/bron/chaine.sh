cd /home/claude/lybron
while ! grep -q FT /tmp/te.log || ! grep -q FR /tmp/ra.log; do sleep 3; done
python3 calage.py && python3 tables.py > /tmp/tab.txt && echo FTAB
python3 cotes_ponts.py; python3 eau.py; python3 passe1.py; python3 nettoie.py; echo FP1; python3 route_tex.py; python3 arbres.py; echo FIN1; python3 passe2.py; echo FIN2; python3 loin.py p1; python3 loin.py p2; echo FIN3
