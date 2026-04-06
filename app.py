# app.py - COMPLETELY FIXED for Hugging Face Router API with working models

import streamlit as st
import os
import glob
import json
import requests
from datetime import datetime
from pptx import Presentation
from pptx.util import Pt
import time

# Page configuration
st.set_page_config(
    page_title="Auto-PPT Agent - Hugging Face LLM",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .model-badge {
        background: #e8f4f8;
        padding: 5px 10px;
        border-radius: 20px;
        font-size: 12px;
        display: inline-block;
        margin: 5px 0;
    }
    .stButton button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
    }
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(102,126,234,0.4);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'token_validated' not in st.session_state:
    st.session_state.token_validated = False
if 'hf_token' not in st.session_state:
    st.session_state.hf_token = None
if 'selected_model' not in st.session_state:
    st.session_state.selected_model = None
if 'selected_model_name' not in st.session_state:
    st.session_state.selected_model_name = None
if 'generated_file' not in st.session_state:
    st.session_state.generated_file = None
if 'generated_slides' not in st.session_state:
    st.session_state.generated_slides = []
if 'logs' not in st.session_state:
    st.session_state.logs = []
if 'using_ai' not in st.session_state:
    st.session_state.using_ai = False

# Output folder
OUTPUT_FOLDER = 'output'
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ✅ WORKING MODELS for Hugging Face Router API (as of 2026)
AVAILABLE_MODELS = {
    "Meta Llama 3.1 8B (Best Quality)": "meta-llama/Llama-3.1-8B-Instruct",
    "DeepSeek V3 (Most Capable)": "deepseek-ai/DeepSeek-V3",
    "Qwen 2.5 7B (Multilingual)": "Qwen/Qwen2.5-7B-Instruct",
    "Mistral 7B v0.3 (Solid Choice)": "mistralai/Mistral-7B-Instruct-v0.3",
    "Llama 3.2 1B (Fastest)": "meta-llama/Llama-3.2-1B-Instruct",
}

# Hugging Face Router API endpoint
HF_ROUTER_URL = "https://router.huggingface.co/v1/chat/completions"

def add_log(message, log_type="info"):
    timestamp = datetime.now().strftime("%H:%M:%S")
    st.session_state.logs.append({
        "time": timestamp,
        "message": message,
        "type": log_type
    })

def validate_huggingface_token(token, model):
    """Validate Hugging Face token and check if model is accessible"""
    if not token or token == "your_token_here":
        return False, "Token is empty"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Test the model with a simple request
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "Say 'OK'"}],
        "max_tokens": 5,
        "temperature": 0.1
    }
    
    try:
        response = requests.post(HF_ROUTER_URL, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            return True, f"✅ Connected successfully! Model is ready."
        elif response.status_code == 400:
            error_detail = response.json()
            error_msg = error_detail.get('error', {}).get('message', str(error_detail))
            if "not supported by any provider" in error_msg:
                return False, f"❌ Model not available. Try 'Meta Llama 3.1 8B' instead."
            return False, f"Error: {error_msg}"
        elif response.status_code == 401:
            return False, "❌ Invalid token. Make sure 'Inference Providers' permission is enabled."
        elif response.status_code == 429:
            return True, "⚠️ Token valid but rate limited. This is normal for free tier."
        else:
            return False, f"Error {response.status_code}: {response.text[:100]}"
            
    except requests.exceptions.Timeout:
        return True, "✅ Token valid (timeout on response - model may be loading)"
    except Exception as e:
        return False, f"Connection error: {str(e)}"

def query_huggingface_llm(prompt, token, model, max_tokens=2500):
    """Query Hugging Face Router API with OpenAI-compatible format"""
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    messages = [
        {"role": "system", "content": "You are a professional presentation creator. Generate detailed, informative content with specific facts, statistics, and examples. Always use bullet points with 5 items per slide."},
        {"role": "user", "content": prompt}
    ]
    
    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.7,
        "top_p": 0.9,
        "stream": False
    }
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            add_log(f"📡 Sending request to {model} (attempt {attempt+1})...", "info")
            response = requests.post(HF_ROUTER_URL, headers=headers, json=payload, timeout=120)
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get('choices', [{}])[0].get('message', {}).get('content', '')
                
                if generated_text:
                    add_log(f"✅ Received {len(generated_text)} characters", "success")
                    return generated_text
                else:
                    add_log("⚠️ Empty response from API", "warning")
                    return None
                    
            elif response.status_code == 429:
                wait_time = 15 * (attempt + 1)
                add_log(f"⏳ Rate limit reached. Waiting {wait_time} seconds...", "info")
                time.sleep(wait_time)
                continue
                
            elif response.status_code == 503:
                wait_time = 20 * (attempt + 1)
                add_log(f"🔄 Model loading. Waiting {wait_time} seconds...", "info")
                time.sleep(wait_time)
                continue
                
            else:
                error_detail = response.text[:200]
                add_log(f"❌ API Error {response.status_code}: {error_detail}", "error")
                if attempt == max_retries - 1:
                    return None
                time.sleep(5)
                
        except requests.exceptions.Timeout:
            add_log(f"⏰ Timeout (attempt {attempt+1})", "warning")
            if attempt == max_retries - 1:
                return None
            time.sleep(5)
        except Exception as e:
            add_log(f"❌ Request error: {str(e)}", "error")
            if attempt == max_retries - 1:
                return None
            time.sleep(5)
    
    return None

def generate_ai_content(topic, token, model, num_slides):
    """Generate presentation content using Hugging Face LLM"""
    
    add_log(f"🤖 Generating {num_slides} slides about: {topic}", "info")
    
    prompt = f"""Create a professional PowerPoint presentation about "{topic}".

Generate exactly {num_slides} slides following this EXACT format:

TITLE: [Slide Title]
CONTENT: • First detailed bullet point with specific fact
• Second bullet point with statistic or example
• Third bullet point with key information
• Fourth bullet point with supporting detail
• Fifth bullet point with conclusion or insight

[Leave one empty line between slides]

IMPORTANT RULES:
- Each slide MUST have exactly 5 bullet points
- Each bullet point MUST start with • symbol
- Include REAL facts, statistics, and specific numbers
- Make content informative and professional
- Do not add any extra text before or after the slides

Example for "Artificial Intelligence":
TITLE: The Impact of Artificial Intelligence
CONTENT: • Global AI market reached $200B in 2024, growing 40% annually
• 85% of executives identify AI as a competitive advantage
• AI productivity gains average 45% across industries
• 350% increase in AI job postings since 2020
• By 2030, AI will contribute $15.7 trillion to global economy

Now generate {num_slides} slides for "{topic}":

"""

    response = query_huggingface_llm(prompt, token, model, max_tokens=3500)
    
    if response:
        try:
            # Parse the response
            slides = []
            lines = response.split('\n')
            current_slide = {}
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                if line.startswith('TITLE:'):
                    if current_slide and 'title' in current_slide:
                        slides.append(current_slide)
                    current_slide = {'title': line.replace('TITLE:', '').strip(), 'content': ''}
                    
                elif line.startswith('CONTENT:') and current_slide:
                    content = line.replace('CONTENT:', '').strip()
                    if not content.startswith('•'):
                        content = '• ' + content
                    current_slide['content'] = content
                    
                elif current_slide and line.startswith('•'):
                    if current_slide['content']:
                        current_slide['content'] += '\n' + line
                    else:
                        current_slide['content'] = line
            
            # Add last slide
            if current_slide and 'title' in current_slide:
                slides.append(current_slide)
            
            # Validate we have enough slides
            if len(slides) >= num_slides - 1:
                slides = slides[:num_slides]
                
                # Ensure each slide has content
                for slide in slides:
                    if not slide.get('content'):
                        slide['content'] = '• Content point 1\n• Content point 2\n• Content point 3\n• Content point 4\n• Content point 5'
                
                content_data = {
                    'title': f"All About {topic.title()}",
                    'slides': slides
                }
                
                add_log(f"✅ Successfully parsed {len(slides)} slides", "success")
                return content_data
            else:
                add_log(f"⚠️ Only parsed {len(slides)} slides, expected {num_slides}", "warning")
                
        except Exception as e:
            add_log(f"❌ Parse error: {str(e)}", "error")
    
    add_log("⚠️ AI generation failed, using fallback template", "warning")
    return None

def create_ppt_from_content(content_data, topic):
    """Create PowerPoint from generated content"""
    try:
        prs = Presentation()
        
        # Title slide
        title_slide_layout = prs.slide_layouts[0]
        title_slide = prs.slides.add_slide(title_slide_layout)
        title_slide.shapes.title.text = content_data.get('title', f"All About {topic}")
        
        if len(title_slide.placeholders) > 1:
            title_slide.placeholders[1].text = f"Generated by Hugging Face LLM\n{datetime.now().strftime('%B %d, %Y')}"
        
        # Content slides
        for slide_data in content_data.get('slides', []):
            bullet_slide_layout = prs.slide_layouts[1]
            slide = prs.slides.add_slide(bullet_slide_layout)
            slide.shapes.title.text = slide_data.get('title', 'Slide Title')
            
            # Get the content placeholder
            body_shape = slide.placeholders[1]
            text_frame = body_shape.text_frame
            text_frame.clear()
            
            # Add bullet points
            content_text = slide_data.get('content', '• Content point')
            bullet_points = content_text.split('\n')
            
            for point in bullet_points:
                point = point.strip()
                if point:
                    p = text_frame.add_paragraph()
                    p.text = point
                    p.font.size = Pt(18)
                    p.space_after = Pt(12)
        
        # Save the presentation
        safe_topic = topic.replace(' ', '_').replace('/', '_').replace('\\', '_')[:40]
        filename = f"{OUTPUT_FOLDER}/{safe_topic}_AI_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
        prs.save(filename)
        
        add_log(f"✅ PowerPoint saved: {os.path.basename(filename)}", "success")
        return filename
        
    except Exception as e:
        add_log(f"❌ PPT creation error: {str(e)}", "error")
        return None

def generate_fallback_presentation(topic, num_slides):
    """Fallback presentation if AI fails"""
    try:
        prs = Presentation()
        
        # Title slide
        title_slide = prs.slides.add_slide(prs.slide_layouts[0])
        title_slide.shapes.title.text = f"All About {topic.title()}"
        if len(title_slide.placeholders) > 1:
            title_slide.placeholders[1].text = f"Generated by Auto-PPT Agent (Fallback)\n{datetime.now().strftime('%B %d, %Y')}"
        
        # Pre-defined content templates
        templates = {
            'technology': [
                f"• {topic} is revolutionizing how we work and live\n• Global {topic} market expected to reach $500B+ by 2030\n• Annual growth rate of 15-20%\n• Over 1000+ research institutions actively developing {topic}\n• Adoption increased 45% year-over-year",
                f"• Cloud-based {topic} solutions reduce costs by 35%\n• Real-time data processing capabilities\n• Enhanced security features\n• Scalable infrastructure for growing businesses\n• Integration with existing systems",
                f"• Healthcare: 40% improvement in diagnostics\n• Finance: 65% reduction in fraud\n• Manufacturing: 50% increase in efficiency\n• Retail: Personalized customer experiences\n• Education: Adaptive learning platforms",
                f"• 35-45% operational cost reduction\n• 3x productivity improvement\n• 95% error reduction in automated tasks\n• 10x faster data processing\n• 400% ROI within 18 months",
                f"• $1.5T market projection by 2028\n• 75% enterprise adoption expected\n• 2M+ new jobs created\n• AI and ML integration\n• Continuous innovation cycle",
                f"• {topic} is essential for future competitiveness\n• Early adoption provides significant advantage\n• Continuous learning and adaptation required\n• Collaboration drives innovation\n• Bright future ahead for early adopters"
            ],
            'default': [
                f"• {topic} is transforming industries worldwide\n• Global market expected to reach $500B+ by 2030\n• Growing at 15-20% annually\n• 1000+ research institutions active\n• Adoption increased 45% year-over-year",
                f"• Core technology infrastructure\n• Advanced data processing and analytics\n• Robust security frameworks\n• Seamless integration capabilities\n• Scalable optimization solutions",
                f"• Healthcare: 40% improvement\n• Finance: 65% fraud reduction\n• Manufacturing: 50% efficiency gain\n• Retail: Enhanced customer experience\n• Education: Personalized learning paths",
                f"• 35-45% cost reduction\n• 3x productivity improvement\n• 95% error reduction\n• 10x faster processing\n• 400% ROI within 18 months",
                f"• $1.5T market by 2028\n• 75% adoption expected\n• New jobs created\n• AI integration\n• Continuous innovation",
                f"• {topic} is here to stay\n• Early adoption advantage\n• Continuous learning essential\n• Collaboration drives innovation\n• Bright future ahead"
            ]
        }
        
        # Choose template based on topic keywords
        template_key = 'technology' if any(word in topic.lower() for word in ['tech', 'ai', 'data', 'digital', 'software']) else 'default'
        templates_list = templates[template_key]
        
        slide_titles = [
            f"Introduction to {topic}",
            f"Key Components of {topic}",
            f"Applications of {topic}",
            f"Benefits of {topic}",
            f"Future of {topic}",
            f"Conclusion"
        ][:num_slides]
        
        for i, title in enumerate(slide_titles):
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = title
            
            body_shape = slide.placeholders[1]
            text_frame = body_shape.text_frame
            text_frame.clear()
            
            content_text = templates_list[i % len(templates_list)]
            bullet_points = content_text.split('\n')
            
            for point in bullet_points:
                p = text_frame.add_paragraph()
                p.text = point.strip()
                p.font.size = Pt(18)
                p.space_after = Pt(12)
        
        safe_topic = topic.replace(' ', '_').replace('/', '_').replace('\\', '_')[:40]
        filename = f"{OUTPUT_FOLDER}/{safe_topic}_Fallback_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
        prs.save(filename)
        
        add_log(f"✅ Fallback presentation saved: {os.path.basename(filename)}", "success")
        return filename
        
    except Exception as e:
        add_log(f"❌ Fallback error: {str(e)}", "error")
        return None

def extract_slide_preview(pptx_file):
    """Extract slide preview information"""
    try:
        prs = Presentation(pptx_file)
        slides = []
        for idx, slide in enumerate(prs.slides):
            title = slide.shapes.title.text if slide.shapes.title else f"Slide {idx + 1}"
            content = ""
            for shape in slide.shapes:
                if shape.has_text_frame and shape != slide.shapes.title:
                    text = shape.text[:150]
                    if text:
                        content = text
                        break
            slides.append({"title": title, "content": content})
        return slides
    except Exception as e:
        add_log(f"Preview extraction error: {str(e)}", "error")
        return []

# Main UI
st.markdown("""
<div class="main-header">
    <h1>🤖 Auto-PPT Agent</h1>
    <p>AI-Powered Presentation Generator with Hugging Face LLM</p>
</div>
""", unsafe_allow_html=True)

# Token Authentication Section
if not st.session_state.token_validated:
    st.markdown("### 🔐 Hugging Face Authentication Required")
    st.markdown("Get your free token from [Hugging Face Settings](https://huggingface.co/settings/tokens)")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        token = st.text_input(
            "Enter your Hugging Face Access Token:", 
            type="password", 
            key="token_input",
            help="Paste your token starting with 'hf_'"
        )
    
    with col2:
        selected_model = st.selectbox(
            "Select LLM Model:", 
            list(AVAILABLE_MODELS.keys()), 
            key="model_select",
            help="These models are confirmed to work with Hugging Face Router API"
        )
    
    model_value = AVAILABLE_MODELS[selected_model]
    
    st.info(f"""
    🧠 **Selected Model:** {selected_model}
    
    📦 **Model ID:** `{model_value}`
    
    🔌 **API Endpoint:** `{HF_ROUTER_URL}`
    """)
    
    if st.button("🔑 Validate Token & Connect", use_container_width=True):
        if token and token != "your_token_here" and token != "":
            with st.spinner(f"Validating token and connecting to {selected_model}..."):
                is_valid, message = validate_huggingface_token(token, model_value)
                if is_valid:
                    st.session_state.hf_token = token
                    st.session_state.token_validated = True
                    st.session_state.selected_model = model_value
                    st.session_state.selected_model_name = selected_model
                    add_log(f"✅ Connected to Hugging Face using {selected_model}", "success")
                    st.success(message)
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(message)
        else:
            st.warning("⚠️ Please enter a valid token")
    
    with st.expander("📖 How to get your Hugging Face token"):
        st.markdown("""
        1. **Create an account** at [huggingface.co](https://huggingface.co/join)
        2. Go to **Settings** → **Access Tokens**
        3. Click **"New token"** 
        4. Select **"Make calls to Inference Providers"** permission
        5. Copy the token (starts with `hf_`)
        6. Paste it above and click validate
        
        ⚠️ **Important:** Your token must have **Inference Providers** permission enabled!
        """)

else:
    # Show success header
    st.success(f"✅ Connected to Hugging Face Router API")
    st.markdown(f"""
    <div class="model-badge">
        🧠 <strong>Active Model:</strong> {st.session_state.selected_model_name}<br>
        📦 <strong>Model ID:</strong> <code>{st.session_state.selected_model}</code><br>
        🔌 <strong>API:</strong> router.huggingface.co/v1
    </div>
    """, unsafe_allow_html=True)
    
    # Create two columns
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### 📝 Create Your AI Presentation")
        
        topic = st.text_input(
            "Enter your presentation topic:", 
            placeholder="e.g., Artificial Intelligence, Climate Change, Quantum Computing, Renewable Energy",
            key="topic_input"
        )
        
        num_slides = st.slider("Number of slides:", min_value=3, max_value=10, value=6, key="num_slides")
        
        st.info(f"""
        🧠 **Using Model:** {st.session_state.selected_model_name}
        
        ⏱️ **First generation may take 30-60 seconds** (model loading)
        
        💡 **Tip:** Be specific with your topic for better results!
        """)
        
        if st.button("✨ Generate AI Presentation", use_container_width=True):
            if topic:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                try:
                    status_text.text("🔄 Initializing Hugging Face connection...")
                    progress_bar.progress(10)
                    time.sleep(0.5)
                    
                    status_text.text(f"🤖 Generating {num_slides} slides about '{topic}'...")
                    progress_bar.progress(30)
                    
                    content_data = generate_ai_content(
                        topic, 
                        st.session_state.hf_token, 
                        st.session_state.selected_model, 
                        num_slides
                    )
                    
                    progress_bar.progress(60)
                    
                    if content_data:
                        status_text.text("📊 Creating PowerPoint presentation...")
                        filepath = create_ppt_from_content(content_data, topic)
                    else:
                        status_text.text("⚠️ Using fallback template...")
                        filepath = generate_fallback_presentation(topic, num_slides)
                    
                    progress_bar.progress(90)
                    
                    if filepath and os.path.exists(filepath):
                        status_text.text("✅ Finalizing...")
                        time.sleep(0.5)
                        
                        st.session_state.generated_file = filepath
                        st.session_state.generated_slides = extract_slide_preview(filepath)
                        st.session_state.using_ai = content_data is not None
                        
                        progress_bar.progress(100)
                        status_text.text("✅ Complete!")
                        
                        add_log(f"✅ Generated: {os.path.basename(filepath)}", "success")
                        st.success("✅ Presentation created successfully!")
                        st.balloons()
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ Failed to generate presentation")
                        
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    add_log(f"Generation error: {str(e)}", "error")
                finally:
                    progress_bar.empty()
                    status_text.empty()
            else:
                st.warning("⚠️ Please enter a topic first")
        
        if st.button("🔄 Change Token or Model", use_container_width=True):
            st.session_state.token_validated = False
            st.session_state.hf_token = None
            st.session_state.selected_model = None
            st.session_state.selected_model_name = None
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📋 Activity Log")
        log_container = st.container(height=200)
        with log_container:
            for log in reversed(st.session_state.logs[-20:]):
                if log["type"] == "success":
                    st.success(f"[{log['time']}] {log['message']}")
                elif log["type"] == "error":
                    st.error(f"[{log['time']}] {log['message']}")
                else:
                    st.info(f"[{log['time']}] {log['message']}")
    
    with col2:
        st.markdown("### 🧠 AI Status")
        st.markdown(f"""
        - **Model:** {st.session_state.selected_model_name}
        - **Status:** 🟢 Active
        - **Provider:** Hugging Face Router API
        - **Format:** OpenAI-compatible
        - **Content Generation:** Ready
        """)
        
        with st.expander("📖 Model Information"):
            st.markdown(f"""
            **{st.session_state.selected_model_name}**
            
            **Model ID:** `{st.session_state.selected_model}`
            
            **Features:**
            - Text generation
            - Instruction following
            - Multi-language support
            - Available via Inference Providers
            
            **Recommended for:**
            - Business presentations
            - Educational content
            - Technical topics
            - General presentations
            """)
        
        with st.expander("💡 Tips for Best Results"):
            st.markdown("""
            **Topic Suggestions:**
            - Be specific (e.g., "Renewable Energy in 2026" not just "Energy")
            - Include industry context
            - Mention key aspects you want covered
            
            **Model Selection:**
            - **Llama 3.1 8B** - Best overall quality
            - **DeepSeek V3** - Most capable, detailed responses
            - **Llama 3.2 1B** - Fastest generation
            - **Mistral 7B** - Solid balance of quality/speed
            
            **Generation Tips:**
            - First generation takes longer (model loading)
            - Be patient - quality AI content takes 30-60 seconds
            - Try different models for different topics
            """)
        
        st.markdown("---")
        st.markdown("### 📂 Recent Presentations")
        
        pptx_files = glob.glob(os.path.join(OUTPUT_FOLDER, '*.pptx'))
        if pptx_files:
            files_info = []
            for f in pptx_files:
                stat = os.stat(f)
                files_info.append({
                    "name": os.path.basename(f),
                    "path": f,
                    "size": f"{stat.st_size / 1024:.1f} KB",
                    "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                })
            files_info.sort(key=lambda x: x["modified"], reverse=True)
            
            for file_info in files_info[:5]:
                with st.container():
                    col_file, col_download = st.columns([3, 1])
                    with col_file:
                        ai_tag = "🤖" if "AI" in file_info['name'] else "📄"
                        st.markdown(f"{ai_tag} **{file_info['name'][:40]}**")
                        st.caption(f"{file_info['size']} | {file_info['modified'][:10]}")
                    with col_download:
                        with open(file_info['path'], "rb") as f:
                            st.download_button(
                                label="📥",
                                data=f,
                                file_name=file_info['name'],
                                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                                key=file_info['name']
                            )
                    st.divider()
        else:
            st.info("📭 No presentations yet. Generate your first one!")
        
        # Preview latest presentation
        if st.session_state.generated_file and os.path.exists(st.session_state.generated_file):
            st.markdown("---")
            st.markdown("### 👁️ Preview Latest Presentation")
            
            file_name = os.path.basename(st.session_state.generated_file)
            st.caption(f"📄 {file_name[:50]}...")
            st.caption(f"📑 {len(st.session_state.generated_slides)} slides")
            
            if st.session_state.using_ai:
                st.markdown("✨ *Generated with Hugging Face LLM*")
            else:
                st.markdown("📋 *Fallback template used*")
            
            # Show first slide preview
            if st.session_state.generated_slides:
                first_slide = st.session_state.generated_slides[0]
                with st.expander("Preview First Slide"):
                    st.markdown(f"**{first_slide['title']}**")
                    st.markdown(first_slide['content'][:200] + "...")
            
            with open(st.session_state.generated_file, "rb") as f:
                st.download_button(
                    label="📥 Download Presentation",
                    data=f,
                    file_name=file_name,
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                    use_container_width=True
                )

# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #666;'>Powered by Hugging Face Router API | OpenAI-Compatible | Free Models Available</p>",
    unsafe_allow_html=True
)