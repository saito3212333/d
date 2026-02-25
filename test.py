import pandas as pd

s = pd.Series(["00:20:33"])
print(pd.to_timedelta(s, errors="coerce"))
print(pd.to_timedelta(s, errors="coerce").dt.total_seconds() / 3600.0)