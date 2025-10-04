#!/usr/bin/env python3
"""
Direct Shopify GraphQL Product Fetcher
This script bypasses MCP and queries Shopify Admin API directly
"""

import requests
import json
import os


def fetch_products_directly():
    """Fetch products directly from Shopify Admin API using GraphQL."""

    # Your Shopify store credentials
    store_url = os.getenv("MYSHOPIFY_DOMAIN")
    access_token = os.getenv("SHOPIFY_ACCESS_TOKEN")

    # GraphQL endpoint
    graphql_url = f"https://{store_url}/admin/api/2024-10/graphql.json"

    # Your GraphQL query
    query = """
    query {
      products(first: 1) {
        nodes {
          id
          title
          variants(first: 1) {
            nodes {
              id
              title
            }
          }
        }
      }
    }
    """

    # Headers for the request
    headers = {
        "Content-Type": "application/json",
        "X-Shopify-Access-Token": access_token,
    }

    # Request payload
    payload = {"query": query}

    print("🛍️  Shopify Direct GraphQL Product Fetcher")
    print("=" * 45)
    print(f"🏪 Store: {store_url}")
    print("📡 Sending GraphQL query...")

    try:
        # Make the request
        response = requests.post(graphql_url, headers=headers, json=payload)

        if response.status_code == 200:
            data = response.json()

            print("✅ Successfully fetched product data!")
            print("\n📦 Product Information:")
            print("=" * 30)
            print(json.dumps(data, indent=2))

            # Extract and display the first product nicely
            if "data" in data and "products" in data["data"]:
                products = data["data"]["products"]["nodes"]
                if products:
                    product = products[0]
                    print(f"\n🎯 First Product:")
                    print(f"   📝 Title: {product['title']}")
                    print(f"   🆔 ID: {product['id']}")

                    if product["variants"]["nodes"]:
                        variant = product["variants"]["nodes"][0]
                        print(f"   🔧 First Variant:")
                        print(f"      📝 Title: {variant['title']}")
                        print(f"      🆔 ID: {variant['id']}")
                else:
                    print("❌ No products found in your store")
            else:
                print("❌ Unexpected response structure")

        else:
            print(
                f"❌ Request failed with status code: {response.status_code}"
            )
            print(f"Response: {response.text}")

    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
    except json.JSONDecodeError as e:
        print(f"❌ JSON parsing error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")


if __name__ == "__main__":
    fetch_products_directly()
