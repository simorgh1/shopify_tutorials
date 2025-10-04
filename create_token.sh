curl -X POST \
  "https://$3.myshopify.com/admin/oauth/access_token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials" \
  -d "client_id=$1" \
  -d "client_secret=$2"
# Usage: ./create_token.sh <client_id> <client_secret> <myshopify_domain>
