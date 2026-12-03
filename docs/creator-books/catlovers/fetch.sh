cd "$(dirname "$0")"; mkdir -p raw
while read i ts id; do [ -s raw/$i.png ] && continue
  curl -sf -m 120 -o raw/$i.png "https://d8j0ntlcm91z4.cloudfront.net/user_3FpkgcX2ClS1uZpslnzuCqE4l4r/hf_20261203_${ts}_${id}.png" || echo "fail $i"
done < urls.txt; ls raw | wc -l
