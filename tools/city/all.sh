set -e
cd /home/claude/city; python3 heights.py | tail -1; python3 roads2.py | sed -n 1p; python3 svf.py | tail -1; (cd gen; python3 pt2.py >/dev/null; python3 pt3.py | tail -1); python3 land.py; python3 cutroads.py > cut.log 2>&1; python3 pack3.py | grep "looks\|trees\|largest"
