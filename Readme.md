# Shopify Product Fetcher Tutorial

## Purpose

This tutorial demonstrates two different approaches to fetch products from a Shopify store:

1. **Direct API Approach**: Making direct GraphQL queries to the Shopify Admin API
2. **MCP Server Approach**: Using the Shopify Model Context Protocol (MCP) server

The repository contains scripts for both approaches, including shell scripts for direct API calls and Python implementations for both methods. This tutorial is designed to help developers understand different ways to interact with Shopify's API and the trade-offs between each approach.

## Prerequisites

Before starting this tutorial, you need:

- A **Shopify trial account** (you can create one at <https://shopify.dev/>)
- **At least one product** manually added to your store through the Shopify admin interface
- Basic knowledge of command line operations
- Python 3.x installed on your system

## Setup Instructions

### 1. Create Your Shopify App

1. Go to the Shopify Developer Dashboard: <https://dev.shopify.com/dashboard/>
2. Create a new app with the name: `product_fetcher`
3. Define the required scope: `read_products`
4. Go to app settings and copy the `client_id` and `secret`
5. Get your store domain by going to <https://admin.shopify.com/> → Settings (bottom left) → Your store settings will show the domain (e.g., xyz.myshopify.com)

### 2. Generate Access Token

Set up your environment variables:

```bash
export CLIENT_ID=your_client_id_here
export CLIENT_SECRET=your_client_secret_here  
export SHOP=your_shop_domain_here
```

Generate the access token:

```bash
./create_token.sh $CLIENT_ID $CLIENT_SECRET $SHOP
```

### 3. Set Environment Variables

After obtaining your access token, set these variables:

```bash
export MYSHOPIFY=your_shop_domain.myshopify.com
export SHOPIFY_ACCESS_TOKEN=your_access_token_here
```

### 4. Install Python Dependencies

```bash
# Create and activate virtual environment (recommended)
python3 -m venv env
source env/bin/activate

# Install required packages
pip install -r requirements.txt
```

## How to Run

### Method 1: Direct API Call (Shell Script)

```bash
./get_products.sh $MYSHOPIFY $SHOPIFY_ACCESS_TOKEN | jq '.data.products.edges[].node | {title, price: .variants.edges[0].node.price}'
```

### Method 2: Direct API Call (Python)

```bash
python3 direct_fetch.py
```

### Method 3: MCP Server Approach

```bash
python3 mcp_fetch_products.py
```

## Project Structure

- `create_token.sh` - Script to generate Shopify access token
- `get_products.sh` - Shell script for direct GraphQL API calls
- `direct_fetch.py` - Python script for direct API calls
- `mcp_fetch_products.py` - Python script using MCP server
- `init_env.sh` - Environment setup helper
- `requirements.txt` - Python dependencies
- `env/` - Python virtual environment

## Tutorial Report: Challenges and Improvement Suggestions

### Challenges Encountered During Development

1. **Shopify CLI Confusion**:
   - The Shopify CLI creates an app but gets stuck in a setup loop requiring a dev store
   - Beginners expect the CLI to initialize everything needed, but it requires manual dev store creation
   - The link to create a dev store is provided during setup, but the process is not intuitive

2. **Developer Dashboard Discovery**:
   - The dev dashboard link (<https://dev.shopify.com/dashboard/>) is not prominently featured
   - New developers struggle to find where to create apps manually
   - The relationship between CLI-created apps and dashboard-created apps is unclear

3. **MCP Server Documentation**:
   - Limited documentation available for Shopify MCP server setup
   - The Shopify AI Assistant doesn't provide helpful information about MCP integration
   - Determining which MCP tools to use requires experimentation
   - No clear examples of MCP tool invocation patterns

4. **Authentication Flow Complexity**:
   - The token generation process involves multiple steps that could be streamlined
   - Environment variable management becomes cumbersome with multiple credentials

### Recommendations for Shopify

1. **Improve CLI Experience**:
   - Integrate dev store creation directly into the CLI workflow
   - Provide clearer guidance when dev store is missing
   - Add CLI commands for basic API operations (like fetching products)

2. **Enhanced Documentation**:
   - Create comprehensive MCP server documentation with practical examples
   - Provide step-by-step tutorials for common API operations
   - Make the developer dashboard more discoverable

3. **Simplified Authentication**:
   - Consider providing a simplified authentication flow for tutorial/learning purposes
   - Offer pre-configured development tokens for trial accounts

4. **Better AI Assistant Integration**:
   - Improve the Shopify AI Assistant's knowledge of MCP server usage
   - Provide contextual help within the developer dashboard

5. **Beginner-Friendly Resources**:
   - Create a dedicated "Getting Started" path that doesn't require CLI complexity
   - Provide working code examples for common operations
   - Offer a sandbox environment with pre-configured credentials

### Conclusion

While both approaches (direct API and MCP server) work effectively, the direct API approach is more straightforward for beginners. The MCP server approach offers more abstraction but requires additional setup complexity that may not be justified for simple operations like fetching products.
