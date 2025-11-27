from fastapi import APIRouter
from backend.agent.models import AccountPlan, ResearchQuery
from backend.agent.researcher import Researcher
from backend.agent.planner import Planner

router = APIRouter()
researcher = Researcher()
planner = Planner()

@router.post("/generate", response_model=AccountPlan)
async def generate_plan_endpoint(query: ResearchQuery):
    # 1. Research
    results = await researcher.research_company(query.company_name)
    
    # 2. Plan
    plan = planner.generate_plan(query.company_name, results)
    return plan
