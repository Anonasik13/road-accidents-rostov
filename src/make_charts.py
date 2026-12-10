"""Построение четырёх графиков по данным о ДТП Ростовской области.

Запуск из корня проекта:  python src/make_charts.py
Графики сохраняются в папку charts/.
"""
import os
import sys
from collections import Counter

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load_data import load_data

MONTH_NAMES = ["янв", "фев", "мар", "апр", "май", "июн",
               "июл", "авг", "сен", "окт", "ноя", "дек"]


def monthly_chart(data):
    """1. Линия: число ДТП по месяцам года (все годы суммарно)."""
    counts = [0] * 12
    for row in data:
        counts[row["month"] - 1] += 1
    fig, ax = plt.subplots()
    ax.plot(range(1, 13), counts, marker="o", color="#c0392b")
    ax.set_title("ДТП по месяцам года, Ростовская область, 2015-2026")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Число ДТП")
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(MONTH_NAMES)
    ax.grid(alpha=0.3)
    fig.savefig("charts/monthly.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def category_chart(data):
    """2. Столбцы: число ДТП по категориям (топ-8)."""
    counts = Counter(row["category"] for row in data)
    top = counts.most_common(8)
    names = [name for name, _ in top]
    values = [value for _, value in top]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(names, values, color="#2c7fb8")
    ax.set_title("Число ДТП по категориям (топ-8)")
    ax.set_xlabel("Категория ДТП")
    ax.set_ylabel("Число ДТП")
    ax.set_ylim(0, max(values) * 1.15)  # ось начинается с нуля
    ax.tick_params(axis="x", rotation=30)
    for label in ax.get_xticklabels():
        label.set_ha("right")
    fig.savefig("charts/by_category.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def histogram_chart(data):
    """3. Гистограмма: распределение числа раненых в одном ДТП."""
    injured = [row["injured"] for row in data]
    fig, ax = plt.subplots()
    ax.hist(injured, bins=range(0, 17), color="#2c7fb8", edgecolor="white")
    ax.set_title("Распределение числа раненых в одном ДТП")
    ax.set_xlabel("Число раненых в одном ДТП")
    ax.set_ylabel("Число ДТП")
    ax.set_xlim(0, 16)
    fig.savefig("charts/histogram_injured.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def scatter_chart(data):
    """4. Точки: карта ДТП по координатам."""
    xs = [row["longitude"] for row in data
          if row["longitude"] is not None and row["latitude"] is not None]
    ys = [row["latitude"] for row in data
          if row["longitude"] is not None and row["latitude"] is not None]
    fig, ax = plt.subplots()
    ax.scatter(xs, ys, s=2, alpha=0.15, color="#c0392b")
    ax.set_title("Расположение ДТП по координатам")
    ax.set_xlabel("Долгота")
    ax.set_ylabel("Широта")
    fig.savefig("charts/scatter_map.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    data = load_data()
    os.makedirs("charts", exist_ok=True)
    monthly_chart(data)
    category_chart(data)
    histogram_chart(data)
    scatter_chart(data)
    print("Графики сохранены в папку charts/")


if __name__ == "__main__":
    main()
