import fastf1 as f1

session = f1.get_session(2024, 'Silverstone', 'R') #R -> Race stats only, Q -> Qualifying stats, P -> Practice stats
session.load()
print(session.results)

print(session.results.iloc[0:10].loc[:,['Abbreviation', 'Position']])