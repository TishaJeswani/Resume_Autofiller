"""
All LangChain chains using Claude Haiku via AWS Bedrock
"""
from langchain_aws import ChatBedrock
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
from schemas import (
    JobRequirements, ResumeContent, MatchAnalysis, 
    TailoredResume, CoverLetter
)
import boto3
import requests
from bs4 import BeautifulSoup
import PyPDF2
import io


class ResumeAutofiller:
    """Main pipeline with all 5 chains using AWS Bedrock"""

        
    def __init__(self, region_name: str = "us-east-1", model_id: str = None):
        """
        Initialize with AWS Bedrock client.
        Uses credentials from AWS CLI configuration.
        
        Args:
            region_name: AWS region where Bedrock is available
            model_id: Optional custom model ID. If None, uses Claude 3 Haiku
        """
        # Create boto3 session (uses default credentials from CLI)
        session = boto3.Session()
        
        # Use Claude 3 Haiku by default (most reliable and widely available)
        if model_id is None:
            model_id = "anthropic.claude-3-haiku-20240307-v1:0"
        
        # Use Claude Haiku via Bedrock (fastest and cheapest)
        self.llm = ChatBedrock(
            model_id=model_id,
            region_name=region_name,
            model_kwargs={
                "temperature": 0,
                "max_tokens": 4096
            },
            credentials_profile_name=None  # Uses default credentials
        )
        
        # Creative LLM for generation
        self.creative_llm = ChatBedrock(
            model_id=model_id,
            region_name=region_name,
            model_kwargs={
                "temperature": 0.3,
                "max_tokens": 4096
            },
            credentials_profile_name=None
        )
        
    def scrape_linkedin_job(self, url: str) -> str:
        """
        Scrape job description from LinkedIn URL
        Note: LinkedIn has anti-scraping measures, may not always work
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try to find job description
            job_desc = soup.find('div', {'class': 'description__text'})
            if job_desc:
                return job_desc.get_text(strip=True, separator='\n')
            
            # Fallback: get all text
            return soup.get_text(strip=True, separator='\n')
            
        except Exception as e:
            raise Exception(f"Failed to scrape LinkedIn URL: {str(e)}. Please paste the job description manually.")
    
    def extract_text_from_pdf(self, pdf_file) -> str:
        """Extract text from PDF resume"""
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    def chain1_extract_job(self, job_text: str) -> JobRequirements:
        """Chain 1: Extract structured job requirements"""
        
        parser = PydanticOutputParser(pydantic_object=JobRequirements)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert recruiter. Extract structured information from job postings.
Focus on technical skills, soft skills, responsibilities, and ATS keywords.
{format_instructions}"""),
            ("human", "Job Posting:\n{job_text}")
        ])
        
        chain = prompt | self.llm | parser
        
        return chain.invoke({
            "job_text": job_text,
            "format_instructions": parser.get_format_instructions()
        })
    
    def chain2_parse_resume(self, resume_text: str) -> ResumeContent:
        """Chain 2: Parse resume into structured format"""
        
        parser = PydanticOutputParser(pydantic_object=ResumeContent)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a resume analyst. Parse resumes into structured data.
Extract name, contact, experiences with achievements, and all skills.
{format_instructions}"""),
            ("human", "Resume:\n{resume_text}")
        ])
        
        chain = prompt | self.llm | parser
        
        return chain.invoke({
            "resume_text": resume_text,
            "format_instructions": parser.get_format_instructions()
        })
    
    def chain3_match_skills(self, job_req: JobRequirements, resume: ResumeContent) -> MatchAnalysis:
        """Chain 3: Match candidate to job requirements"""
        
        parser = PydanticOutputParser(pydantic_object=MatchAnalysis)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a career strategist. Match candidate qualifications to job requirements.
Provide relevance scores (0-100) for each skill match.
Score 90-100: Expert level match
Score 70-89: Strong match
Score 50-69: Moderate match
Score below 50: Weak or no match
{format_instructions}"""),
            ("human", """Job Requirements:
{job_requirements}

Candidate Profile:
{candidate_profile}

Analyze the match and provide scores.""")
        ])
        
        chain = prompt | self.llm | parser
        
        return chain.invoke({
            "job_requirements": job_req.model_dump_json(indent=2),
            "candidate_profile": resume.model_dump_json(indent=2),
            "format_instructions": parser.get_format_instructions()
        })
    
    def chain4_generate_bullets(
        self, 
        resume: ResumeContent, 
        job_req: JobRequirements, 
        match: MatchAnalysis
    ) -> TailoredResume:
        """Chain 4: Generate tailored resume bullets"""
        
        parser = PydanticOutputParser(pydantic_object=TailoredResume)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert resume writer. Create compelling, ATS-optimized resume bullets.

Rules:
- Start with strong action verbs (Led, Architected, Delivered, Optimized)
- Include quantified results (%, $, time saved, scale)
- Naturally incorporate job keywords
- Keep bullets concise (20-30 words)
- Use past tense for previous roles

{format_instructions}"""),
            ("human", """Original Resume:
{resume}

Target Job:
{job_requirements}

Skills to Highlight:
{top_matches}

Create a tailored resume with optimized bullets and a professional summary.""")
        ])
        
        chain = prompt | self.creative_llm | parser
        
        # Get top matched skills
        top_skills = [m.skill_name for m in match.top_matches[:5]]
        
        return chain.invoke({
            "resume": resume.model_dump_json(indent=2),
            "job_requirements": job_req.model_dump_json(indent=2),
            "top_matches": ", ".join(top_skills),
            "format_instructions": parser.get_format_instructions()
        })
    
    def chain5_generate_cover_letter(
        self,
        job_req: JobRequirements,
        match: MatchAnalysis,
        company_info: str = ""
    ) -> CoverLetter:
        """Chain 5: Generate personalized cover letter"""
        
        parser = PydanticOutputParser(pydantic_object=CoverLetter)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert career advisor. Write compelling, personalized cover letters.

Structure:
1. Opening: Express enthusiasm for the specific role
2. Body Paragraph 1: Connect top skill/experience to job requirement
3. Body Paragraph 2: Highlight another key qualification
4. Closing: Call to action and appreciation

Keep it concise (250-350 words), professional yet personable.
{format_instructions}"""),
            ("human", """Job Details:
{job_requirements}

Top Matching Skills:
{top_matches}

Company Context:
{company_info}

Write a personalized cover letter.""")
        ])
        
        chain = prompt | self.creative_llm | parser
        
        top_matches = "\n".join([
            f"- {m.skill_name}: {m.evidence}" 
            for m in match.top_matches[:3]
        ])
        
        return chain.invoke({
            "job_requirements": job_req.model_dump_json(indent=2),
            "top_matches": top_matches,
            "company_info": company_info or "No additional context provided",
            "format_instructions": parser.get_format_instructions()
        })
    
    def process_application(
        self,
        job_text: str,
        resume_text: str,
        company_info: str = "",
        include_cover_letter: bool = True
    ) -> dict:
        """Run full pipeline"""
        
        # Chain 1: Extract job requirements
        job_req = self.chain1_extract_job(job_text)
        
        # Chain 2: Parse resume
        resume = self.chain2_parse_resume(resume_text)
        
        # Chain 3: Match skills
        match = self.chain3_match_skills(job_req, resume)
        
        # Chain 4: Generate tailored resume
        tailored = self.chain4_generate_bullets(resume, job_req, match)
        
        # Chain 5: Generate cover letter (optional)
        cover_letter = None
        if include_cover_letter:
            cover_letter = self.chain5_generate_cover_letter(
                job_req, match, company_info
            )
        
        return {
            "job_requirements": job_req,
            "original_resume": resume,
            "match_analysis": match,
            "tailored_resume": tailored,
            "cover_letter": cover_letter
        }