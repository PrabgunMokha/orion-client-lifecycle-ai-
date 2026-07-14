from typing import List, Dict, Any


class LeadIntelligence:
    """Analyzes lead interactions and provides scoring and insights."""
    
    def __init__(self):
        pass
    
    def analyze_interactions(self, interactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyzes interaction history to extract insights."""
        if not interactions:
            return {
                "total_interactions": 0,
                "interaction_types": {},
                "engagement_score": 0,
                "insights": []
            }
        
        interaction_types = {}
        for interaction in interactions:
            itype = interaction.get("type", "Unknown")
            interaction_types[itype] = interaction_types.get(itype, 0) + 1
        
        # Simple engagement score based on interaction count and variety
        engagement_score = min(100, len(interactions) * 15 + len(interaction_types) * 10)
        
        insights = []
        if len(interactions) >= 4:
            insights.append("High engagement level with multiple touchpoints")
        if any("call" in itype.lower() for itype in interaction_types.keys()):
            insights.append("Direct communication established")
        if any("visit" in itype.lower() for itype in interaction_types.keys()):
            insights.append("On-site engagement demonstrated")
        
        return {
            "total_interactions": len(interactions),
            "interaction_types": interaction_types,
            "engagement_score": engagement_score,
            "insights": insights
        }
    
    def correlate_with_closed_deals(self, interactions: List[Dict[str, Any]], 
                                   closed_deals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Correlates current interactions with historical closed deal patterns."""
        # Placeholder for correlation logic
        return {
            "similarity_score": 75,
            "likely_outcome": "positive",
            "recommendation": "Continue current engagement strategy"
        }
