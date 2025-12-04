
import random, time
def _rand(a,b): return round(random.uniform(a,b),2)
class SyntheticVarietyGenerator:
    def __init__(self, seed=0, n_varieties=20):
        random.seed(seed)
        self.varieties = self._make_varieties(n_varieties)
        self.locations = self._make_locations(6)
        self._make_history()
    def _make_varieties(self,n):
        crops = ['rice','wheat','maize']
        vars = []
        for i in range(n):
            crop = random.choice(crops)
            name = f'{crop.upper()}_VAR_{i+1}'
            vars.append({
                'id': i, 'name': name, 'crop': crop,
                'genetic_profile': {'markers': [random.random() for _ in range(8)]},
                'expected_yield': round(random.uniform(2.0,8.0),2),
                'disease_resistance': random.choice(['low','medium','high']),
                'disease_profile': {'blast': random.random(), 'blight': random.random()}
            })
        return vars
    def _make_locations(self,n):
        locs = []
        for i in range(n):
            lat = 20.7 + random.random()*(26.6-20.7)
            lon = 88.0 + random.random()*(92.7-88.0)
            locs.append({'id':i,'name':f'Region {i+1}','lat':lat,'lon':lon})
        return locs
    def _make_history(self):
        now = int(time.time())
        self.history = []
        for i in range(24):
            entry = {'t': now - (23-i)*30*86400, 'yields': []}
            for v in self.varieties:
                entry['yields'].append({'variety': v['name'], 'yield': round(v['expected_yield'] * random.uniform(0.7,1.2),2)})
            self.history.append(entry)
    def get_varieties(self):
        return self.varieties
    def get_locations(self):
        return self.locations
    def get_history(self):
        return self.history
    def get_historical_yields(self):
        # aggregate top varieties avg yield over time
        out = []
        for h in self.history:
            avg = sum([x['yield'] for x in h['yields']])/len(h['yields'])
            out.append({'t': h['t'], 'avg_yield': round(avg,2)})
        return out
    def get_climate_summary(self, location_id):
        return {'temp_mean': 26 + random.random()*4, 'precip_mm': random.random()*200, 'growing_degree_days': random.uniform(800,1400)}
    def get_soil_summary(self, location_id):
        return {'soil_type': random.choice(['sandy','loam','clay']), 'pH': round(random.uniform(5.5,7.5),2)}
