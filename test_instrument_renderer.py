from instrument_renderer import render
assert 'High temperature' in render(60, 2000, 110)
assert 'Normal temperature' in render(60, 2000, 90)
print('Cluster tests passed')
