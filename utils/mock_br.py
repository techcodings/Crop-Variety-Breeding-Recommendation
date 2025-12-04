
def get_genetic_summary():
    # Mock genetic summary similar to what BrAPI might return (population markers averaged)
    return {'population_markers': [0.5 + (i%5)*0.05 for i in range(8)]}
