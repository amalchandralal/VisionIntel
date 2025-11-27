from typing import List
from backend.agent.models import AccountPlan, AccountPlanSection, ResearchResult
import google.generativeai as genai
import os
import json

class Planner:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
        else:
            self.model = None

    def generate_plan(self, company_name: str, research_results: List[ResearchResult]) -> AccountPlan:
        if not self.model:
            return AccountPlan(
                company_name=company_name,
                sections=[
                    AccountPlanSection(title="Error", content="No Gemini API Key provided.")
                ]
            )

        # Prepare context from real search results
        context = "\n\n".join([f"Source: {r.source} ({r.url})\nContent: {r.content}" for r in research_results])
        
        prompt = f"""
        You are a senior account executive creating a strategic account plan for {company_name}.
        Use the following REAL-TIME research data to generate the plan. 
        Do not hallucinate facts. If the data is missing, state that.

        RESEARCH DATA:
        {context}

        Generate a JSON object with the following structure:
        {{
            "company_name": "{company_name}",
            "sections": [
                {{ "title": "Executive Summary", "content": "High-level overview of the company's current state, recent news, and financial health." }},
                {{ "title": "Financial Analysis", "content": "Key financial metrics, revenue growth, and market performance based on the data." }},
                {{ "title": "Competitive Landscape", "content": "Major competitors and {company_name}'s position in the market." }},
                {{ "title": "Strategic Opportunities", "content": "Recommended sales strategies or partnership opportunities based on their recent moves." }}
            ]
        }}
        Return ONLY the JSON.
        """

        try:
            response = self.model.generate_content(prompt)
            text = response.text.replace('```json', '').replace('```', '').strip()
            data = json.loads(text)
            
            return AccountPlan(**data)
        except Exception as e:
            print(f"ERROR: Plan generation failed: {e}")
            return AccountPlan(
                company_name=company_name,
                sections=[AccountPlanSection(title="Generation Error", content=str(e))]
            )
