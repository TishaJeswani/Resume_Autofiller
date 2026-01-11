# Resume Autofiller AI

An intelligent application that analyzes job postings and automatically tailors your resume to match specific positions. Uses AI to rewrite your experience bullets, optimize for ATS systems, and generate personalized cover letters.

## Features

- **Analyzes Job Postings**: Extracts required skills, responsibilities, and important keywords
- **Parses Your Resume**: Understands your work experience, achievements, and skills
- **Matches & Scores**: Evaluates how well you fit the role (0-100 scoring system)
- **Rewrites Resume Bullets**: Optimizes your experience with job-specific keywords and metrics
- **Generates Cover Letters**: Creates personalized letters emphasizing your best matches
- **LinkedIn Integration**: Can fetch job descriptions directly from LinkedIn URLs

## How It Works

The application uses a 5-step AI pipeline:

1. **Extract Job Requirements** - Identifies technical skills, soft skills, and keywords from the posting
2. **Parse Your Resume** - Structures your experiences and qualifications
3. **Match Analysis** - Scores each of your skills against job requirements
4. **Tailor Resume** - Rewrites bullets to highlight relevant experience
5. **Generate Cover Letter** - Creates a personalized letter based on top matches

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

The application will open at `http://localhost:8501`

## Dependencies

```
streamlit
langchain
langchain-aws
pydantic
boto3
requests
beautifulsoup4
PyPDF2
```

## Usage Instructions

1. **Input Job Description**
   - Paste the job posting text directly, OR
   - Enter a LinkedIn job URL to auto-fetch

2. **Upload Your Resume**
   - Support for PDF or TXT formats
   - Your master resume with all experiences

3. **Add Context (Optional)**
   - Include any additional company information
   - Helps generate better cover letters

4. **Generate**
   - Click "Generate Tailored Resume"
   - Wait 15-30 seconds for processing

5. **Review Results**
   - See your match score and analysis
   - Review tailored resume bullets
   - Read generated cover letter
   - Download or copy-paste sections

## Example Output

### Match Analysis
```
Match Score: 85% (Strong)
Top Skills: 3
Missing Skills: 2
Recommendations: 4

Top Matches:
- Python - 95/100
  Evidence: 5+ years building production systems

- AWS - 90/100
  Evidence: Managed cloud infrastructure at scale
```

### Tailored Resume Bullet

**Original:**
> Worked on data processing pipelines

**Tailored:**
> Architected scalable data processing pipelines using Python and AWS Lambda, reducing processing time by 60% and handling 10M+ daily events

**Keywords Added:** Python, AWS Lambda, scalable

## Project Structure

```
resume-autofiller/
│
├── app.py              # Streamlit UI and user interface
├── chains.py           # AI pipeline with 5 processing chains
├── schemas.py          # Data models for structured outputs
├── requirements.txt    # Python dependencies
└── README.md          # Documentation
```

## Technology Stack

- **LangChain** - AI chain orchestration
- **Streamlit** - Web interface
- **Pydantic** - Data validation and schemas
- **AWS Bedrock** - Claude AI model hosting
- **BeautifulSoup** - LinkedIn scraping
- **PyPDF2** - PDF text extraction

## Common Issues

**LinkedIn scraping fails**
- LinkedIn has anti-scraping protection
- Solution: Copy-paste job description manually

**PDF text extraction issues**
- Some PDFs have complex formatting
- Solution: Convert to TXT or copy-paste text directly

**Processing takes too long**
- Normal processing: 15-30 seconds
- If longer, check your internet connection

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## Important Note

This tool generates AI-powered content. **Always review and personalize** the output before submitting applications. Use it as a starting point, not a final product.

---

Built to help job seekers optimize their applications.