import matplotlib.pyplot as plt

import fastf1 as f1
import fastf1.plotting as f1plt

f1plt.setup_mpl(mpl_timedelta_support=True, color_scheme='fastf1')

race = f1.get_session(2021, 'Abu Dhabi', 'R')
race.load()
print(race.results)
fig, ax = plt.subplots(figsize = (8,5))
drivers = ('HAM', 'VER')
for driver in drivers:
    laps = race.laps.pick_drivers(driver).pick_quicklaps().reset_index()
    style = f1plt.get_driver_style(driver, ['color', 'linestyle'], session = race)
    ax.plot(laps['LapTime'], **style, label = driver)

ax.set_xlabel("Lap Number")
ax.set_ylabel("Lap Time")
ax.legend()
plt.title("2021 Abu Dhabi GP - Fastest Laps Comparison")
plt.show()