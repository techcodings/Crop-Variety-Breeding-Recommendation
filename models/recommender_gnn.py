
import math, random
class VarietyRecommender:
    """A simple recommender that scores varieties by matching crop + climate + soil + genetic marker similarity.
    Replace with a GNN + multimodal transformer + MuZero RL in production.
    """
    def __init__(self): pass
    def _score_genetic(self, var_profile, genetic_summary):
        # simple cosine-ish similarity on marker vectors
        v = var_profile.get('markers',[])
        g = genetic_summary.get('population_markers', [])
        if not v or not g: return 0.0
        n = min(len(v), len(g))
        dot = sum(v[i]*g[i] for i in range(n))
        mag = (sum(x*x for x in v)**0.5) * (sum(x*x for x in g)**0.5)
        return dot/(mag+1e-6)
    def recommend(self, crop, location_id, climate, soil, preferred, genetic_summary, varieties, target_yield=None, disease_concerns=None, sowing_date=None):
        # filter by crop
        cand = [v for v in varieties if v['crop']==crop]
        scored = []
        for v in cand:
            # climate suitability: favor higher expected_yield in similar climates (mock)
            climate_score = max(0, 1 - abs(climate['temp_mean'] - 26)/10)
            soil_score = 1.0 if soil['soil_type']=='loam' else 0.8
            gen_score = self._score_genetic(v['genetic_profile'], genetic_summary)
            disease_score = {'low':0.6,'medium':0.8,'high':1.0}.get(v['disease_resistance'],0.7)
            # combine into final score
            final = 0.35*climate_score + 0.2*soil_score + 0.2*gen_score + 0.15*disease_score
            # adjust for user target yield (if provided)
            if target_yield:
                # boost varieties with expected_yield near target
                diff = abs(v['expected_yield'] - float(target_yield))
                final *= max(0.7, 1 - diff/10)
            # penalize if disease concerns present and variety lacks resistance
            if disease_concerns:
                for dc in (disease_concerns or []):
                    # simplistic check: if disease marker low, reduce score
                    if v['disease_profile'].get(dc,0) < 0.4:
                        final *= 0.9
            scored.append({'variety': v['name'], 'expected_yield': v['expected_yield'], 'disease_resistance_score': int(disease_score*100), 'climate_suitability_score': int(climate_score*100), 'soil_suitability_score': int(soil_score*100), 'final_score': final})
        # sort and return top 10
        scored.sort(key=lambda x: x['final_score'], reverse=True)
        # boost preferred varieties slightly
        for s in scored:
            if s['variety'] in preferred:
                s['final_score'] += 0.05
        return scored[:10]
