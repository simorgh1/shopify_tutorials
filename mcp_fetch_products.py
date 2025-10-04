import asyncio
import json
import os
from contextlib import AsyncExitStack
from typing import Optional

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Note: Install required library: pip install mcp
# Set your Shopify details below or via environment variables
SHOPIFY_ACCESS_TOKEN = os.getenv(
    "SHOPIFY_ACCESS_TOKEN", "shpat_your_access_token_here"
)  # Replace or set env
SHOPIFY_DOMAIN = os.getenv(
    "MYSHOPIFY_DOMAIN", "my.myshopify.com"
)  # Replace or set env


class ShopifyMCPClient:
    def __init__(self):
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()

    async def connect_to_server(self):
        """Connect to the local Shopify MCP server via stdio transport."""
        # Spawn the shopify-mcp server using npx with env vars for token and domain
        server_params = StdioServerParameters(
            command="npx",
            args=[
                "shopify-mcp"
            ],  # Assumes shopify-mcp package; install via npm if needed
            env={
                "SHOPIFY_ACCESS_TOKEN": SHOPIFY_ACCESS_TOKEN,
                "MYSHOPIFY_DOMAIN": SHOPIFY_DOMAIN,
            },
        )

        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        self.stdio, self.write = stdio_transport
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )

        await self.session.initialize()
        print("Connected to Shopify MCP server.")

        # List available tools to verify
        response = await self.session.list_tools()
        tools = [tool.name for tool in response.tools]
        print("Available tools:", tools)

    async def fetch_products(self, limit: int = 2):
        """Call the get-products tool to fetch products (equivalent to GraphQL products(first: limit))."""
        if not self.session:
            raise ValueError("Not connected to server.")

        # Assuming 'get-products' tool exists (from MCP server docs); adjust if named differently
        tool_name = "get-products"
        tool_args = {
            "limit": limit
        }  # Optional: add "searchTitle": "some query"

        result = await self.session.call_tool(tool_name, tool_args)
        return result

    async def display_products(self):
        """Fetch and pretty-print products."""
        result = await self.fetch_products(limit=2)
        if result.isError:
            print("Error fetching products:", result.content)
            return

        print("\n" + "=" * 80)
        print("🛍️  SHOPIFY PRODUCTS")
        print("=" * 80)

        product_count = 0

        for item in result.content:
            if hasattr(item, "text"):
                try:
                    # Try to parse the JSON response
                    data = json.loads(item.text)

                    # Check different possible response formats
                    product_list = []

                    # Format 1: Direct GraphQL response
                    if "data" in data and "products" in data["data"]:
                        products_data = data["data"]["products"]
                        if "nodes" in products_data:
                            product_list = products_data["nodes"]
                        elif "edges" in products_data:
                            product_list = [
                                edge["node"] for edge in products_data["edges"]
                            ]

                    # Format 2: Direct products array
                    elif "products" in data:
                        product_list = data["products"]

                    # Format 3: Products in different structure
                    elif isinstance(data, list):
                        # If data is directly a list of products
                        product_list = data

                    # Format 4: Single product
                    elif "title" in data and "id" in data:
                        # Single product object
                        product_list = [data]

                    if product_list:

                        for product in product_list:
                            product_count += 1

                            # Extract product information
                            title = product.get("title", "No Title")
                            description = product.get(
                                "description", "No Description"
                            )
                            if len(description) > 100:
                                description = description[:100] + "..."

                            # Get price - try different formats
                            price = "Price not available"

                            # Format 1: priceRange (from MCP response)
                            if "priceRange" in product:
                                min_price = product["priceRange"]["minPrice"]
                                amount = min_price["amount"]
                                currency = min_price["currencyCode"]
                                price = f"{amount} {currency}"

                            # Format 2: variants array
                            elif "variants" in product:
                                variants = product["variants"]
                                variant_list = []
                                if isinstance(variants, list):
                                    variant_list = variants
                                elif "nodes" in variants and variants["nodes"]:
                                    variant_list = variants["nodes"]
                                elif "edges" in variants and variants["edges"]:
                                    variant_list = [
                                        edge["node"]
                                        for edge in variants["edges"]
                                    ]

                                if variant_list:
                                    first_variant = variant_list[0]
                                    if "price" in first_variant:
                                        price = f"${first_variant['price']}"

                            # Get image URL - try different formats
                            image_url = "No Image"

                            # Format 1: Direct imageUrl field (from MCP response)
                            if "imageUrl" in product:
                                image_url = product["imageUrl"]

                            # Format 2: images array
                            elif "images" in product:
                                images = product["images"]
                                image_list = []
                                if isinstance(images, list):
                                    image_list = images
                                elif "nodes" in images and images["nodes"]:
                                    image_list = images["nodes"]
                                elif "edges" in images and images["edges"]:
                                    image_list = [
                                        edge["node"]
                                        for edge in images["edges"]
                                    ]

                                if image_list:
                                    first_image = image_list[0]
                                    if "url" in first_image:
                                        image_url = first_image["url"]
                                    elif "src" in first_image:
                                        image_url = first_image["src"]

                            # Print formatted product info
                            print(f"\n📦 Product #{product_count}")
                            print(f"   📝 Title: {title}")
                            print(f"   📄 Description: {description}")
                            print(f"   💰 Price: {price}")
                            print(f"   🖼️  Image: {image_url}")
                            print("-" * 60)

                    else:
                        # If no product data, show the raw response
                        print(f"Raw response: {item.text[:200]}...")

                except json.JSONDecodeError:
                    # If not JSON, print as text
                    print(f"Text response: {item.text}")
            else:
                # Fallback for non-text content
                print("Non-text content:", str(item)[:200])

        if product_count == 0:
            print("❌ No products found or unexpected response format")
        else:
            print(f"\n✅ Found {product_count} product(s)")
        print("=" * 80)

    async def cleanup(self):
        """Clean up resources."""
        await self.exit_stack.aclose()


async def main():
    client = ShopifyMCPClient()
    try:
        await client.connect_to_server()
        await client.display_products()
    # print(os.getenv("SHOPIFY_ACCESS_TOKEN"))
    # print(os.getenv("MYSHOPIFY_DOMAIN"))

    finally:
        await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
