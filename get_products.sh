curl -X POST \
  https://$1.myshopify.com/admin/api/2025-10/graphql.json \
  -H 'Content-Type: application/json' \
  -H "X-Shopify-Access-Token: $2" \
  -d '{
    "query": "{ products(first: 2) { edges { node { id title handle description images(first: 1) { edges { node { src } } } variants(first: 1) { edges { node { price } } } } } } }"
  }'
# Usage: ./get_products.sh <myshopify_domain> <access_token>
