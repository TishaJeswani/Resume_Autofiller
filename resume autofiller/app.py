"""
Streamlit UI for Resume Autofiller (AWS Bedrock Version)
"""
import streamlit as st
from chains import ResumeAutofiller
import json
from datetime import datetime
import boto3
from botocore.exceptions import NoCredentialsError, ClientError

# Page config
st.set_page_config(
    page_title="Resume Autofiller AI",
    page_icon="📄",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: #667eea;
        padding: 1rem 0;
    }
    .stProgress > div > div > div > div {
        background-color: #667eea;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'results' not in st.session_state:
    st.session_state.results = None
if 'aws_configured' not in st.session_state:
    st.session_state.aws_configured = False
if 'aws_region' not in st.session_state:
    st.session_state.aws_region = "us-east-1"

# Header
st.markdown('<h1 class="main-header">📄 Resume Autofiller AI</h1>', unsafe_allow_html=True)
st.markdown("### Transform job postings into tailored resumes with Claude Haiku via AWS Bedrock")

# Function to check AWS credentials
def check_aws_credentials():
    """Check if AWS credentials are properly configured"""
    try:
        sts = boto3.client('sts')
        identity = sts.get_caller_identity()
        return True, identity
    except NoCredentialsError:
        return False, "No AWS credentials found. Please configure AWS CLI."
    except ClientError as e:
        return False, f"AWS credentials error: {str(e)}"
    except Exception as e:
        return False, f"Error checking credentials: {str(e)}"

# Sidebar
with st.sidebar:
    st.header("⚙️ AWS Bedrock Settings")
    
    # AWS Region selector
    aws_region = st.selectbox(
        "AWS Region",
        ["us-east-1", "us-west-2", "ap-southeast-1", "eu-west-1"],
        help="Select the AWS region where Bedrock is available"
    )
    st.session_state.aws_region = aws_region
    
    # Model selector
    model_options = {
        "Claude 3 Haiku (Recommended)": "anthropic.claude-3-haiku-20240307-v1:0",
        "Claude 3 Sonnet": "anthropic.claude-3-sonnet-20240229-v1:0",
        "Claude 3.5 Haiku (Newer)": "anthropic.claude-3-5-haiku-20241022-v1:0",
        "Claude 3.5 Sonnet": "anthropic.claude-3-5-sonnet-20241022-v2:0",
    }
    
    selected_model = st.selectbox(
        "Claude Model",
        options=list(model_options.keys()),
        help="Select Claude model (3 Haiku is most reliable)"
    )
    st.session_state.model_id = model_options[selected_model]
    st.caption(f"Model ID: `{st.session_state.model_id}`")
    
    st.divider()
    if st.button("🔍 Check AWS Configuration", use_container_width=True):
        with st.spinner("Checking AWS credentials..."):
            is_configured, result = check_aws_credentials()
            
            if is_configured:
                st.session_state.aws_configured = True
                st.success("✅ AWS credentials configured!")
                with st.expander("📋 AWS Identity"):
                    st.json(result)
            else:
                st.session_state.aws_configured = False
                st.error(f"❌ {result}")
    
    # Display status
    if st.session_state.aws_configured:
        st.success("✅ AWS Ready")
    else:
        st.warning("⚠️ Check AWS configuration")
    
    st.divider()
    
    # Options
    include_cover_letter = st.checkbox("Generate Cover Letter", value=True)
    
    st.divider()
    
    st.markdown("""
    ### 📖 How to Use
    1. Configure AWS credentials via CLI
    2. Check AWS configuration above
    3. Paste job description OR LinkedIn URL
    4. Upload resume (PDF or TXT)
    5. Click Generate
    6. Download results
    
    ### 🔧 AWS Setup
    Required AWS permissions:
    - `bedrock:InvokeModel`
    - Access to Claude Haiku model
    
    Configure AWS CLI:
    ```bash
    aws configure
    ```
    Or use IAM role (EC2/Lambda)
    """)
    
    st.divider()
    
    # Stats
    if 'jobs_processed' not in st.session_state:
        st.session_state.jobs_processed = 0
    st.metric("Jobs Processed", st.session_state.jobs_processed)

# Check AWS configuration before proceeding
if not st.session_state.aws_configured:
    st.warning("⚠️ Please check your AWS configuration in the sidebar to get started")
    st.info("""
    💡 **AWS Setup Required**
    
    This application uses AWS Bedrock with Claude Haiku. You need:
    1. AWS CLI configured with credentials (`aws configure`)
    2. IAM permissions for Bedrock (`bedrock:InvokeModel`)
    3. Access to Claude models in your AWS account
    
    Click "Check AWS Configuration" in the sidebar to verify.
    """)
    st.stop()

# Main content
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("🔗 Job Posting")
    
    # Option to paste or use LinkedIn URL
    input_method = st.radio(
        "Input Method",
        ["Paste Job Description", "LinkedIn URL"],
        horizontal=True
    )
    
    job_text = ""
    
    if input_method == "LinkedIn URL":
        linkedin_url = st.text_input(
            "LinkedIn Job URL",
            placeholder="https://www.linkedin.com/jobs/view/...",
            help="Paste the LinkedIn job posting URL"
        )
        
        if linkedin_url:
            if st.button("🔍 Fetch from LinkedIn", type="secondary"):
                with st.spinner("Fetching job description..."):
                    try:
                        pipeline = ResumeAutofiller(region_name=st.session_state.aws_region)
                        job_text = pipeline.scrape_linkedin_job(linkedin_url)
                        st.success("✅ Job description fetched!")
                        st.session_state.fetched_job_text = job_text
                    except Exception as e:
                        st.error(f"❌ {str(e)}")
                        st.info("💡 Try pasting the job description manually instead")
            
            # Show fetched text
            if 'fetched_job_text' in st.session_state:
                job_text = st.text_area(
                    "Fetched Job Description (you can edit)",
                    value=st.session_state.fetched_job_text,
                    height=300
                )
    else:
        job_text = st.text_area(
            "Paste Job Description",
            height=300,
            placeholder="Paste the full job description here...",
            help="Copy the entire job posting from LinkedIn, Indeed, etc."
        )
    
    # Show character count
    if job_text:
        st.caption(f"Characters: {len(job_text)}")

with col2:
    st.subheader("📄 Your Resume")
    uploaded_file = st.file_uploader(
        "Upload Resume (PDF or TXT format)",
        type=['pdf', 'txt'],
        help="Upload your master resume"
    )
    
    resume_text = ""
    
    if uploaded_file:
        file_type = uploaded_file.name.split('.')[-1].lower()
        st.success(f"✅ Loaded: {uploaded_file.name}")
        
        try:
            if file_type == 'pdf':
                # Extract text from PDF
                with st.spinner("Extracting text from PDF..."):
                    import PyPDF2
                    pdf_reader = PyPDF2.PdfReader(uploaded_file)
                    resume_text = ""
                    for page in pdf_reader.pages:
                        resume_text += page.extract_text() + "\n"
                    resume_text = resume_text.strip()
                    st.session_state.resume_text = resume_text
            else:
                # Read TXT file
                uploaded_file.seek(0)
                resume_text = uploaded_file.read().decode('utf-8')
                st.session_state.resume_text = resume_text
            
            # Show preview
            with st.expander("👁️ Preview Resume"):
                preview_text = resume_text[:500] + "..." if len(resume_text) > 500 else resume_text
                st.text(preview_text)
                st.caption(f"Total characters: {len(resume_text)}")
                
        except Exception as e:
            st.error(f"❌ Error reading file: {str(e)}")
            resume_text = ""
    
    st.divider()
    
    company_info = st.text_area(
        "Company Info (Optional)",
        height=100,
        placeholder="Any additional context about the company...",
        help="This helps generate a better cover letter"
    )

# Process button
st.divider()
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    process_btn = st.button(
        "🚀 Generate Tailored Resume",
        type="primary",
        use_container_width=True
    )

# Processing
if process_btn:
    # Validation
    if not job_text:
        st.error("❌ Please paste a job description or fetch from LinkedIn")
        st.stop()
    
    if not uploaded_file:
        st.error("❌ Please upload your resume")
        st.stop()
    
    # Get resume text from session state or read file
    if 'resume_text' not in st.session_state or not st.session_state.resume_text:
        st.error("❌ Please upload a valid resume file")
        st.stop()
    
    resume_text = st.session_state.resume_text
    
    # Progress
    progress_bar = st.progress(0)
    status = st.empty()
    
    try:
        # Initialize pipeline with AWS Bedrock
        status.text("🔧 Initializing AI pipeline with AWS Bedrock...")
        pipeline = ResumeAutofiller(
            region_name=st.session_state.aws_region,
            model_id=st.session_state.model_id
        )
        progress_bar.progress(10)
        
        # Step 1
        status.text("🔍 Analyzing job posting...")
        progress_bar.progress(25)
        
        # Step 2
        status.text("📄 Parsing your resume...")
        progress_bar.progress(40)
        
        # Step 3
        status.text("🎯 Matching skills to requirements...")
        progress_bar.progress(60)
        
        # Step 4
        status.text("✍️ Generating tailored resume bullets...")
        progress_bar.progress(80)
        
        # Step 5
        if include_cover_letter:
            status.text("💌 Writing personalized cover letter...")
        progress_bar.progress(90)
        
        # Process
        results = pipeline.process_application(
            job_text=job_text,
            resume_text=resume_text,
            company_info=company_info,
            include_cover_letter=include_cover_letter
        )
        
        progress_bar.progress(100)
        status.text("✅ Complete!")
        
        # Save to session
        st.session_state.results = results
        st.session_state.jobs_processed += 1
        
        # Small delay for visual feedback
        import time
        time.sleep(0.5)
        
        st.rerun()
        
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        
        # Show helpful error messages
        if "credentials" in str(e).lower() or "unauthorizedexception" in str(e).lower():
            st.warning("🔑 AWS credentials issue. Please check your AWS CLI configuration.")
            st.code("aws configure")
        elif "accessdeniedexception" in str(e).lower():
            st.warning("🚫 Permission denied. Your IAM role needs 'bedrock:InvokeModel' permission.")
        elif "throttling" in str(e).lower() or "rate" in str(e).lower():
            st.warning("⏳ Rate limit reached. Please wait a moment and try again.")
        elif "resourcenotfound" in str(e).lower():
            st.warning(f"❌ Claude Haiku model not available in region {st.session_state.aws_region}. Try a different region.")
        else:
            st.exception(e)

# Display Results (same as before)
if st.session_state.results:
    results = st.session_state.results
    
    st.divider()
    st.header("🎉 Your Application is Ready!")
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    match_analysis = results['match_analysis']
    
    with col1:
        score = match_analysis.overall_score
        st.metric(
            "Match Score", 
            f"{score}%",
            delta="Strong" if score >= 75 else "Good" if score >= 60 else "Fair"
        )
    
    with col2:
        st.metric("Top Skills", len(match_analysis.top_matches))
    
    with col3:
        st.metric("Missing Skills", len(match_analysis.missing_skills))
    
    with col4:
        st.metric("Recommendations", len(match_analysis.recommendations))
    
    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📄 Tailored Resume",
        "💌 Cover Letter",
        "📊 Match Analysis",
        "💾 Download"
    ])
    
    with tab1:
        st.subheader("Your Tailored Resume")
        
        tailored = results['tailored_resume']
        
        # Summary
        st.markdown("### 📝 Professional Summary")
        st.info(tailored.summary)
        
        # Experiences
        st.markdown("### 💼 Work Experience")
        for exp in tailored.experiences:
            with st.expander(f"**{exp.title}** at {exp.company} ({exp.duration})", expanded=True):
                for bullet in exp.bullets:
                    st.markdown(f"• {bullet.tailored}")
                    if bullet.keywords_added:
                        st.caption(f"✨ Keywords added: {', '.join(bullet.keywords_added)}")
        
        # Skills
        st.markdown("### 🎯 Key Skills")
        st.write(", ".join(tailored.skills))
        
        # Copy button
        st.divider()
        full_resume_text = f"""
{tailored.summary}

WORK EXPERIENCE

""" + "\n\n".join([
            f"{exp.title} at {exp.company} ({exp.duration})\n" + 
            "\n".join([f"• {b.tailored}" for b in exp.bullets])
            for exp in tailored.experiences
        ]) + f"\n\nSKILLS\n{', '.join(tailored.skills)}"
        
        st.text_area("📋 Copy Resume Text", full_resume_text, height=200)
    
    with tab2:
        if results['cover_letter']:
            st.subheader("Your Personalized Cover Letter")
            cover = results['cover_letter']
            
            # Display formatted letter
            st.markdown("---")
            st.markdown(cover.full_letter)
            st.markdown("---")
            
            st.divider()
            
            st.markdown("**💡 Key Points Emphasized:**")
            for point in cover.key_points:
                st.markdown(f"• {point}")
            
            st.divider()
            
            # Copy-friendly version
            st.text_area("📋 Copy Cover Letter", cover.full_letter, height=300)
        else:
            st.info("💌 Cover letter generation was not enabled")
    
    with tab3:
        st.subheader("Detailed Match Analysis")
        
        # Top matches
        st.markdown("### ✅ Your Strongest Matches")
        for match in match_analysis.top_matches:
            score_color = "🟢" if match.score >= 80 else "🟡" if match.score >= 60 else "🟠"
            st.success(f"{score_color} **{match.skill_name}** - {match.score}/100")
            st.caption(f"Evidence: {match.evidence}")
        
        # Missing skills
        if match_analysis.missing_skills:
            st.markdown("### ⚠️ Skills to Address")
            for skill in match_analysis.missing_skills:
                st.warning(f"❌ {skill}")
            
            st.info("💡 Tip: Mention related skills or willingness to learn in your cover letter")
        else:
            st.success("🎉 No critical skill gaps detected!")
        
        # Recommendations
        st.markdown("### 💡 Strategic Recommendations")
        for i, rec in enumerate(match_analysis.recommendations, 1):
            st.info(f"{i}. {rec}")
    
    with tab4:
        st.subheader("Download Your Application Package")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Resume JSON
            resume_json = json.dumps(results['tailored_resume'].model_dump(), indent=2)
            st.download_button(
                "📄 Resume (JSON)",
                data=resume_json,
                file_name=f"resume_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col2:
            # Cover letter TXT
            if results['cover_letter']:
                st.download_button(
                    "💌 Cover Letter (TXT)",
                    data=results['cover_letter'].full_letter,
                    file_name=f"cover_letter_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            else:
                st.button("💌 Cover Letter", disabled=True, use_container_width=True)
        
        with col3:
            # Full analysis
            full_data = {
                "job_requirements": results['job_requirements'].model_dump(),
                "match_analysis": results['match_analysis'].model_dump(),
                "tailored_resume": results['tailored_resume'].model_dump(),
                "cover_letter": results['cover_letter'].model_dump() if results['cover_letter'] else None
            }
            
            st.download_button(
                "📊 Full Analysis (JSON)",
                data=json.dumps(full_data, indent=2),
                file_name=f"analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        st.divider()
        
        # Text versions for easy copy-paste
        st.markdown("### 📋 Copy-Paste Sections")
        
        copy_col1, copy_col2 = st.columns(2)
        
        with copy_col1:
            st.text_area(
                "Professional Summary",
                value=results['tailored_resume'].summary,
                height=150,
                help="Copy this for your resume"
            )
        
        with copy_col2:
            skills_text = ", ".join(results['tailored_resume'].skills)
            st.text_area(
                "Skills Section",
                value=skills_text,
                height=150,
                help="Copy this for your resume"
            )
    
    # Action buttons at bottom
    st.divider()
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("🔄 Process Another Job", use_container_width=True):
            st.session_state.results = None
            st.rerun()
    
    with col2:
        st.button("📧 Email Results", use_container_width=True, disabled=True, help="Coming soon!")
    
    with col3:
        st.button("🔗 Share", use_container_width=True, disabled=True, help="Coming soon!")

# Footer
st.divider()
st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>Built with ❤️ using LangChain + AWS Bedrock + Claude Haiku + Streamlit</p>
        <p style='font-size: 0.9rem;'>⚠️ Always review AI-generated content before submitting</p>
        <p style='font-size: 0.8rem;'>💰 Using AWS Bedrock Claude Haiku: ~$0.008 per application</p>
    </div>
""", unsafe_allow_html=True)