import asyncio
import sys
import io
from config import NICHES
from video_finder import find_product_video
from ai_extractor import extract_product_name
from amazon_finder import find_amazon_product

if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

async def test_pipeline():
    print("--- Test Started ---")
    query = NICHES["home"]["query"]
    print(f"1. Searching TikTok for: {query}")
    video = await asyncio.to_thread(find_product_video, query)
    print(f"Video found: {video['title'][:100]}...")
    print(f"Platform: {video['platform']}")

    print("\n2. Extracting Product Name via AI")
    product_name = await asyncio.to_thread(extract_product_name, video['title'], video.get('description', ''))
    print(f"Extracted Name: '{product_name}'")

    print("\n3. Testing Amazon Search URL (Fallback)")
    amazon = await asyncio.to_thread(find_amazon_product, product_name, "All")
    print(f"Search URL Built: {amazon['affiliate_url']}")
    print("--- Test Completed ---")

if __name__ == "__main__":
    asyncio.run(test_pipeline())
