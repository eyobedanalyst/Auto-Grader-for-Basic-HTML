import streamlit as st
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin
import time

# Page configuration
st.set_page_config(
    page_title="Mr Eyobed Auto Grader",
    page_icon="📝",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        text-align: center;
        color: #1f77b4;
        font-size: 3em;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .sub-header {
        text-align: center;
        color: #666;
        font-size: 1.2em;
        margin-bottom: 5px;
    }
    .motto {
        text-align: center;
        font-style: italic;
        color: #888;
        font-size: 1.1em;
        margin-bottom: 30px;
    }
    .score-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        font-size: 2em;
        font-weight: bold;
        margin: 20px 0;
    }
    .feedback-box {
        background-color: #fff3cd;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #ffc107;
        margin: 10px 0;
    }
    .success-box {
        background-color: #d4edda;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #28a745;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">📝 Mr Eyobed Auto Grader</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">WEB DESIGN Course</p>', unsafe_allow_html=True)
st.markdown('<p class="motto">"Do things Genuinely"</p>', unsafe_allow_html=True)

st.markdown("---")

# Function to convert GitHub URL to raw content URL
def get_raw_url(github_url):
    """Convert GitHub repository URL to raw content URL for index.html"""
    github_url = github_url.strip().rstrip('/')
    
    # Handle different GitHub URL formats
    if 'github.com' in github_url:
        # Remove .git if present
        github_url = github_url.replace('.git', '')
        
        # Convert to raw.githubusercontent.com format
        parts = github_url.replace('https://github.com/', '').split('/')
        if len(parts) >= 2:
            user = parts[0]
            repo = parts[1]
            return f"https://raw.githubusercontent.com/{user}/{repo}/main/index.html", f"https://raw.githubusercontent.com/{user}/{repo}/master/index.html"
    
    return None, None

# Function to check HTML structure
def check_html_structure(html_content):
    """Check if HTML has good structure"""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    has_doctype = bool(re.search(r'<!DOCTYPE\s+html>', html_content, re.IGNORECASE))
    has_html = soup.find('html') is not None
    has_head = soup.find('head') is not None
    has_body = soup.find('body') is not None
    has_title = soup.find('title') is not None
    
    structure_score = sum([has_doctype, has_html, has_head, has_body, has_title])
    
    return structure_score >= 4, {
        'doctype': has_doctype,
        'html': has_html,
        'head': has_head,
        'body': has_body,
        'title': has_title
    }

# Function to check Bootstrap links
def check_bootstrap(html_content):
    """Check if Bootstrap CSS and JS are included"""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Check for Bootstrap CSS
    has_bootstrap_css = False
    for link in soup.find_all('link', rel='stylesheet'):
        href = link.get('href', '')
        if 'bootstrap' in href.lower():
            has_bootstrap_css = True
            break
    
    # Check for Bootstrap JS
    has_bootstrap_js = False
    for script in soup.find_all('script'):
        src = script.get('src', '')
        if 'bootstrap' in src.lower():
            has_bootstrap_js = True
            break
    
    return has_bootstrap_css, has_bootstrap_js

# Function to submit to Google Form
def submit_to_form(name, score):
    """Submit the score to Google Form"""
    try:
        # Google Form entry IDs (you may need to adjust these)
        form_url = "https://docs.google.com/forms/u/0/d/e/1FAIpQLSeNFXOcIpjEPFPqcpw5-DxjyQJvYTd7GvjXxh0rwIqvZDHNRg/formResponse"
        
        # These are common entry IDs, but you might need to inspect your form to get the correct ones
        form_data = {
            'entry.1234567890': name,  # Replace with actual entry ID for name
            'entry.0987654321': score  # Replace with actual entry ID for score
        }
        
        response = requests.post(form_url, data=form_data)
        return response.status_code == 200
    except Exception as e:
        st.error(f"Error submitting to form: {str(e)}")
        return False

# Main grading function
def grade_repository(github_url, student_name):
    """Grade the GitHub repository"""
    score = 0
    feedback = []
    details = {}
    
    with st.spinner('🔍 Analyzing repository...'):
        # Get raw URL
        raw_url_main, raw_url_master = get_raw_url(github_url)
        
        if not raw_url_main:
            st.error("❌ Invalid GitHub URL format!")
            return None, None
        
        # Try to fetch index.html
        html_content = None
        try:
            response = requests.get(raw_url_main, timeout=10)
            if response.status_code == 200:
                html_content = response.text
            else:
                # Try master branch if main doesn't work
                response = requests.get(raw_url_master, timeout=10)
                if response.status_code == 200:
                    html_content = response.text
        except:
            pass
        
        # Check 1: index.html exists (3 points)
        if html_content:
            score += 3
            feedback.append("✅ index.html file found (+3 points)")
            details['has_index'] = True
        else:
            feedback.append("❌ index.html file not found (0 points)")
            details['has_index'] = False
            return score, feedback
        
        time.sleep(0.5)  # Brief pause for effect
        
        # Check 2: Good HTML structure (2 points)
        has_structure, structure_details = check_html_structure(html_content)
        if has_structure:
            score += 2
            feedback.append("✅ Good HTML structure found (+2 points)")
        else:
            feedback.append("❌ HTML structure needs improvement (0 points)")
            missing = [k for k, v in structure_details.items() if not v]
            if missing:
                feedback.append(f"   Missing: {', '.join(missing)}")
        
        details['structure'] = structure_details
        
        time.sleep(0.5)
        
        # Check 3: Bootstrap CSS and JS (5 points)
        has_css, has_js = check_bootstrap(html_content)
        bootstrap_score = 0
        
        if has_css and has_js:
            bootstrap_score = 5
            feedback.append("✅ Bootstrap CSS and JS both included (+5 points)")
        elif has_css or has_js:
            bootstrap_score = 2
            if has_css:
                feedback.append("⚠️ Bootstrap CSS found but JS missing (+2 points)")
            else:
                feedback.append("⚠️ Bootstrap JS found but CSS missing (+2 points)")
        else:
            feedback.append("❌ Bootstrap CSS and JS not found (0 points)")
        
        score += bootstrap_score
        details['bootstrap'] = {'css': has_css, 'js': has_js}
    
    return score, feedback

# Input section
col1, col2 = st.columns([2, 1])

with col1:
    student_name = st.text_input("👤 Student Name:", placeholder="Enter your full name")

with col2:
    st.write("")  # Spacer

github_url = st.text_input("🔗 GitHub Repository URL:", placeholder="https://github.com/username/repository")

st.markdown("---")

# Grade button
if st.button("🎯 Grade My Project", type="primary", use_container_width=True):
    if not student_name:
        st.error("⚠️ Please enter your name!")
    elif not github_url:
        st.error("⚠️ Please enter a GitHub repository URL!")
    else:
        score, feedback = grade_repository(github_url, student_name)
        
        if score is not None:
            # Display score
            if score >= 8:
                color = "#28a745"  # Green
                emoji = "🌟"
            elif score >= 5:
                color = "#ffc107"  # Yellow
                emoji = "👍"
            else:
                color = "#dc3545"  # Red
                emoji = "📚"
            
            st.markdown(f'<div class="score-box" style="color: {color};">{emoji} Score: {score}/10</div>', unsafe_allow_html=True)
            
            # Display feedback
            st.subheader("📋 Detailed Feedback:")
            for fb in feedback:
                if "✅" in fb:
                    st.markdown(f'<div class="success-box">{fb}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="feedback-box">{fb}</div>', unsafe_allow_html=True)
            
            # Recommendations
            st.subheader("💡 Recommendations:")
            if score < 10:
                if score < 3:
                    st.warning("Make sure your index.html file is in the root directory of your repository.")
                if score >= 3 and score < 5:
                    st.info("Add proper HTML structure: DOCTYPE, html, head, body, and title tags.")
                if score >= 5 and score < 10:
                    st.info("Include both Bootstrap CSS and JS links in your HTML file.")
            else:
                st.success("Perfect score! Your project meets all requirements! 🎉")
            
            # Submit to form button
            st.markdown("---")
            if st.button("📤 Submit Score to Google Form", type="secondary", use_container_width=True):
                st.info("🔗 Opening Google Form to submit your score...")
                st.markdown(f'Please submit your score manually using this link: [Submit Score]({github_url})')
                st.info(f"**Name:** {student_name}\n\n**Score:** {score}/10")
                st.markdown(f'[Click here to submit to Google Form](https://forms.gle/ayUKagrz2AQKX5K79)')

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #888; padding: 20px;'>
        <p>Made with ❤️ for Web Design Students</p>
        <p style='font-size: 0.9em;'>Remember: "Do things Genuinely"</p>
    </div>
""", unsafe_allow_html=True)