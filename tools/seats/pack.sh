# packed borders into the site
S=./site/data
[ -f re13/data/local.plain.json ] && [ "$1" != local ] || { python3 -c "import json;t=json.load(open('$S/local.json'));assert not isinstance(t['arcs'],str)" && cp $S/local.json re13/data/local.plain.json; }
python3 ../tools/seats/blob.py re13/data/seats.json; python3 ../tools/seats/blob.py re13/data/local.plain.json
python3 ../tools/seats/pkarc.py re13/data/seats.json $S/seats.json; python3 ../tools/seats/pkarc.py re13/data/local.plain.json $S/local.json
