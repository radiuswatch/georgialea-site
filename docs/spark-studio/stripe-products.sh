#!/bin/bash
# Creates the Spark Studio products in Stripe (one-time prices, USD). Idempotency keys stop duplicates on a re-run.
set -u
mk() { # key name cents description credits kind
  curl -sS https://api.stripe.com/v1/products -H "Authorization: Bearer sk_dummy" \
    -H "Idempotency-Key: spark-studio-2026-12-20-$1" \
    --data-urlencode "name=$2" \
    --data-urlencode "description=$4" \
    --data-urlencode "default_price_data[currency]=usd" \
    --data-urlencode "default_price_data[unit_amount]=$3" \
    --data-urlencode "metadata[site]=spark-studio" \
    --data-urlencode "metadata[kind]=$6" \
    --data-urlencode "metadata[credits]=$5" \
  | python3 -c "
import sys,json
d=json.load(sys.stdin)
if 'error' in d: print('ERROR', d['error'].get('message')); sys.exit()
print(d['id'], d['default_price'], d['livemode'] and 'live' or 'test', '|', d['name'])"
}
mk topup-10  "Spark Studio credits: \$10 top-up"  1000  "1,000 credits (100 credits per \$1). 1 credit = 1 cent. Credits never expire." 1000 topup
mk topup-25  "Spark Studio credits: \$25 top-up"  2500  "2,625 credits: 2,500 + 125 bonus (105 credits per \$1, 5% bonus). Credits never expire." 2625 topup
mk topup-50  "Spark Studio credits: \$50 top-up"  5000  "5,500 credits: 5,000 + 500 bonus (110 credits per \$1, 10% bonus). Credits never expire." 5500 topup
mk topup-100 "Spark Studio credits: \$100 top-up" 10000 "11,500 credits: 10,000 + 1,500 bonus (115 credits per \$1, 15% bonus). Credits never expire." 11500 topup
mk book-cover    "Spark Studio Book author: Cover only"            300  "A front cover for a book, made in Spark Studio." 300 book
mk book-coloring "Spark Studio Book author: Coloring book (20 pages)" 600 "A 20-page coloring book with cover, print-ready PDF for Amazon KDP." 600 book
mk book-picture  "Spark Studio Book author: Kids' picture book"    950  "A kids' picture book with story, pictures and cover, print-ready PDF and e-book." 950 book
mk book-novel    "Spark Studio Book author: Novel"                2950 "A full novel with outline, chapters, editing pass and cover, print-ready PDF and e-book." 2950 book
