import sys
import os
sys.stdout.reconfigure(encoding='utf-8')
from mcp.server.fastmcp import FastMCP
from pptx import Presentation

# Initialize MCP server - NO json_encoder parameter!
mcp = FastMCP("ppt-server")

presentation = None
ppt_filename = None

# ✅ Use a safe folder name to avoid conflicts
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
output_folder = os.path.join(BASE_DIR, "ppt_output")  # safe new folder

# ✅ Ensure the folder exists
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

@mcp.tool()
def create_presentation(filename: str) -> str:
    """Create a new PowerPoint presentation"""
    global presentation, ppt_filename
    if not filename.endswith(".pptx"):
        filename += ".pptx"
    ppt_filename = os.path.join(output_folder, filename)  # fixed variable name
    presentation = Presentation()
    return f"✅ Presentation created at: {ppt_filename}"

@mcp.tool()
def add_slide(title: str, content: str) -> str:
    """Add a slide with title and bullet points"""
    global presentation
    if presentation is None:
        return "❌ Error: Please create a presentation first."
    if not title.strip():
        return "❌ Error: Slide title cannot be empty."
    if not content.strip():
        return "❌ Error: Slide content cannot be empty."
    try:
        slide_layout = presentation.slide_layouts[1]  # Title + Content layout
        slide = presentation.slides.add_slide(slide_layout)
        slide.shapes.title.text = title
        bullet_text = content.strip()
        if len(slide.placeholders) > 1:
            slide.placeholders[1].text = bullet_text
        else:
            slide.shapes.add_textbox(50, 100, 800, 400).text = bullet_text
        return f"✅ Slide added: {title}"
    except Exception as e:
        return f"❌ Error adding slide: {e}"

@mcp.tool()
def save_presentation() -> str:
    """Save the presentation to disk"""
    global presentation, ppt_filename
    if presentation is None:
        return "❌ Error: No presentation created."
    if ppt_filename is None:
        return "❌ Error: Filename not set."
    try:
        presentation.save(ppt_filename)
        return f"✅ Presentation saved: {ppt_filename}"
    except Exception as e:
        return f"❌ Error saving: {e}"

@mcp.tool()
def search_topic(topic: str) -> str:
    """Fetch a summary about a topic from Wikipedia"""
    try:
        import wikipedia
        summary = wikipedia.summary(topic, sentences=3)
        return summary
    except ImportError:
        return "⚠️ Run: pip install wikipedia"
    except Exception as e:
        return f"❌ Could not fetch info: {e}"

if __name__ == "__main__":
    print("🚀 Starting MCP PPT Server...")
    mcp.run()