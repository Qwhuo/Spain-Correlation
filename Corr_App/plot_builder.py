import pandas as pd
import numpy as np
import random
import matplotlib.pyplot as plt
from pathlib import Path

from weather_spain import load_data

APP_DIR = Path(__file__).resolve().parent

plt.style.use(APP_DIR / "spain.mplstyle")

class PlotBuilder:
    def __init__(self, city="barcelona", amount=30):
        self.data_path = APP_DIR / "weather_data"

        self.city = city
        self.amount = amount

        self.features = None

        self._data = None

        self.refresh(city)

    def refresh(self, *cities, days=30, end_date=None):
        existing_cities = [city.name[:city.name.find("_")] for city in self.data_path.glob(f"*.csv")]
        if end_date is None and len([city for city in cities if city in existing_cities]) == len(existing_cities):
            return
        for city in cities:
            if city in existing_cities:
                for file in self.data_path.glob(f"*{city}*.csv"):
                    file.unlink()
        print(cities)
        load_data(*cities, days=days, end_date=end_date)

    @property
    def data(self):
        if self._data is None:
            self._data = self.form_random_data()
        return self._data

    def form_random_data(self) -> pd.DataFrame:
        self.refresh(self.city)
        df = pd.DataFrame()
        for file in self.data_path.glob(f"*{self.city}*.csv"):
            df = pd.concat([df, pd.read_csv(file)], ignore_index=True)
        all_columns = list(df.select_dtypes(include=["number", "float", "int"]).columns)
        cols = self.features if self.features else random.sample(all_columns, 2)
        indices = random.sample(range(df.shape[0]), self.amount)
        print(indices)
        self._data = pd.DataFrame(df.loc[indices, cols])
        print(self._data.head(10))
        return self._data

    def count_corr(self):
        df = self.data.copy()
        df["x_avg"] = df.iloc[:,0].mean()
        df["y_avg"] = df.iloc[:,1].mean()
        corr = ((df.iloc[:,0] - df["x_avg"]) * (df.iloc[:,1] - df["y_avg"])).sum() / np.sqrt(((df.iloc[:,0] - df["x_avg"])**2).sum() * ((df.iloc[:,1] - df["y_avg"])**2).sum())
        return corr

    def build_plot(self):
        df = self.data.copy()
        cols = list(df.columns)[:2]
        fig, ax = plt.subplots()
        ax.scatter(
            df[cols[0]], df[cols[1]],
            alpha=0.9
        )
        ax.set_title(" & ".join(cols) + " Correlation")
        # ax.text(0.95, 0.9, f"Correlation (R): {self.count_corr()}", transform=ax.transAxes, ha="right", va="top", bbox={
        #     "boxstyle": "round, pad=0.5",
        #     "facecolor": "#E5E8D5",
        #     "edgecolor": "#788D65",
        #     "alpha": 0.73
        # })
        return fig

    def set_city(self, city):
        self.city = city
        self._data = None
        return self

    def set_amount(self, amount):
        self.amount = amount
        self._data = None
        return self
