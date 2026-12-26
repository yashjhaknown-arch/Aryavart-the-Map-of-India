
S="up rj mh mp tn wb br ka gj ap ts pb kl as hr hp jk mz cg uk ga sk py dl od tr ml"
rm -f lg/oldrun9.done lg/old9.fail
NP=4 python3 ../tools/old-borders/old2.py $S > lg/old2_9.txt 2>&1
NP=4 python3 ../tools/old-borders/old3.py $S > lg/old3_9.txt 2>&1
python3 ../tools/old-borders/old5.py > lg/old5_9.txt 2>&1 || echo fail > lg/old9.fail
python3 ../tools/results/pre15.py > lg/pre15_9.txt 2>&1 || echo fail > lg/old9.fail
ONLY=1 python3 ../tools/results/cand15.py > lg/cand15_9.txt 2>&1 || echo fail > lg/old9.fail
ONLY=1 python3 ../tools/results/link15.py > lg/link15_9.txt 2>&1 || echo fail > lg/old9.fail
echo done > lg/oldrun9.done
