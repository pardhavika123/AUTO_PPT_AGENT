import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic.v1.fields import FieldInfo as FieldInfoV1
from langchain_huggingface import HuggingFaceEndpoint
import re

def extract_bullets(text, max_points=5):
    points = re.split(r"[\n,;•\-]+", text)
    points = [p.strip() for p in points if p.strip()]
    return points[:max_points]

async def run_client(topic: str):
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"]
    )

    async with stdio_client(server_params) as (read, write):          # ✅ Fix 1
        async with ClientSession(read, write) as session:
            await session.initialize()                                 # ✅ Fix 2
            print("✅ Connected to MCP Server")

            llm = HuggingFaceEndpoint(                                 # ✅ Fix 4
                repo_id="google/flan-t5-large",
                temperature=0.5,
                max_new_tokens=512
            )

            # Step 1: Create presentation
            create_resp = await session.call_tool(
                "create_presentation", {"filename": f"{topic}_AutoPPT.pptx"}
            )
            print(create_resp.content[0].text)                         # ✅ Fix 3

            # Step 2: Generate 5 slide titles
            titles_text = llm.invoke(f"Plan 5 slide titles for a presentation about {topic}:")
            titles = extract_bullets(titles_text, max_points=5)
            print(f"📝 Planned Slides: {titles}")

            # Step 3: Add slides
            for title in titles:
                content_text = llm.invoke(
                    f"Write 3-5 concise bullet points for slide titled '{title}' about {topic}:"
                )
                bullets = extract_bullets(content_text, max_points=5)
                await session.call_tool(
                    "add_slide", {"title": title, "content": ', '.join(bullets)}
                )
                print(f"✅ Slide added: {title}")

            # Step 4: Search info
            search_resp = await session.call_tool("search_topic", {"topic": topic})
            print(f"🔎 {search_resp.content[0].text}")

            # Step 5: Save
            save_resp = await session.call_tool("save_presentation", {})
            result = save_resp.content[0].text
            print(f"✅ {result}")
            return result

if __name__ == "__main__":
    user_topic = input("Enter your presentation topic: ")
    output = asyncio.run(run_client(user_topic))
    print("✅ Agent finished:\n", output)