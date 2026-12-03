# usage: bash fetch.sh < lines "index HHMMSS" (date 20261203); joins with ids.tsv and downloads raw/<index>.png
B=https://d8j0ntlcm91z4.cloudfront.net/user_3FpkgcX2ClS1uZpslnzuCqE4l4r/hf_20261203_
while read i t; do j=$(awk -v i=$i '$1==i{print $2}' ids.tsv); [ -s raw/$i.png ] || curl -sf -o raw/$i.png "$B${t}_$j.png" || echo "FAIL $i"; done
ls raw | wc -l
