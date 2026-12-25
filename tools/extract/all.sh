set -e
python3 pack.py | tail -1; python3 ov.py; python3 tex.py; python3 bundle.py; python3 pt2.py | tail -1; python3 pt3.py | grep -v unnamed | tail -14; python3 paths.py | tail -1; ls ../site/data | wc -l; du -sh ../site
