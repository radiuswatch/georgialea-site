# usage: bash get.sh < lines "index url"; saves raw/<index>.png and appends to jobs.tsv
while read i u; do [ -f raw/$i.png ] || curl -sf -o raw/$i.png "$u" && echo "$i $u" >> jobs.tsv; done
