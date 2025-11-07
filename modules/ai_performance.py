
from typing import Dict, Any

def simulate(shorts:int, images:int, weekly_posts:int)->Dict[str,Any]:
    eng = min(0.95, 0.35 + 0.03*shorts + 0.04*images + 0.02*weekly_posts)
    ctr = min(0.16, 0.02 + 0.003*shorts + 0.004*images)
    reach = int(1200 * (1 + 0.5*weekly_posts) * (1 + 0.8*images/ (shorts+1)))
    return {"engagement_pct": int(eng*100), "ctr_pct": round(ctr*100,1), "reach": reach}
