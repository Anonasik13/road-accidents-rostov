"""Расчёт показателей по ДТП Ростовской области.

Запуск из корня проекта:  python src/analysis.py
Результаты печатаются в консоль и записываются в results/answers.txt.
"""
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load_data import load_data

MONTH_NAMES = ["январь", "февраль", "март", "апрель", "май", "июнь",
               "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"]

ANSWERS_PATH = "results/answers.txt"


# ---------- 1. Общие суммы ----------
def total_victims(data):
    """Суммарное число погибших, раненых и всех пострадавших."""
    dead = sum(row["dead"] for row in data)
    injured = sum(row["injured"] for row in data)
    return dead, injured, dead + injured


# ---------- 2. Подсчёт по категориям ----------
def count_by_category(data):
    """Словарь: категория ДТП -> число аварий."""
    return Counter(row["category"] for row in data)


def victims_by_category(data):
    """Словарь: категория ДТП -> суммарное число пострадавших."""
    result = defaultdict(int)
    for row in data:
        result[row["category"]] += row["dead"] + row["injured"]
    return result


def max_category(counts):
    """Категория с самым большим значением."""
    return max(counts.items(), key=lambda item: item[1])


# ---------- 3. Значения по месяцам ----------
def monthly_accidents(data):
    """Список из 12 чисел: сколько ДТП было в каждом месяце (все годы)."""
    counts = [0] * 12
    for row in data:
        counts[row["month"] - 1] += 1
    return counts


def month_of_max(counts):
    """Месяц (1-12) с максимальным числом ДТП."""
    return counts.index(max(counts)) + 1


# ---------- 4. Сравнение двух групп ----------
def compare_groups(data):
    """Сравнение Ростова-на-Дону и остальной области."""
    groups = {"Ростов-на-Дону": [], "Остальная область": []}
    for row in data:
        key = "Ростов-на-Дону" if row["is_rostov"] else "Остальная область"
        groups[key].append(row)
    stats = {}
    for name, rows in groups.items():
        dead = sum(r["dead"] for r in rows)
        injured = sum(r["injured"] for r in rows)
        stats[name] = {
            "accidents": len(rows),
            "dead": dead,
            "injured": injured,
            # коэффициент тяжести: доля погибших среди всех пострадавших
            "severity": dead / (dead + injured) if dead + injured else 0,
        }
    return stats


# ---------- 5. Своё вычисляемое число ----------
def average_victims_per_accident(data):
    """Среднее число пострадавших на одно ДТП (нет в CSV в готовом виде)."""
    return (sum(r["dead"] + r["injured"] for r in data)) / len(data)


# ---------- NumPy ----------
def numpy_block(data):
    """Анализ числовых столбцов средствами NumPy."""
    injured_arr = np.array([r["injured"] for r in data])
    print("\n=== NumPy: анализ столбца injured_count ===")
    print(f"Форма массива: {injured_arr.shape}")
    print(f"Среднее число раненых на ДТП: {injured_arr.mean():.3f}")
    print(f"Максимум раненых в одном ДТП: {injured_arr.max()}")

    above = injured_arr[injured_arr > injured_arr.mean()]
    print(f"ДТП с числом раненых выше среднего: {len(above)}")

    # таблица из двух столбцов: погибшие и раненые
    table = np.array([[r["dead"], r["injured"]] for r in data])
    print("\n=== NumPy: таблица dead_count / injured_count ===")
    print(f"Форма таблицы: {table.shape}")
    print("Срез [:3, :2]:")
    print(table[:3, :2])
    return injured_arr, table


# ---------- Запуск ----------
def main():
    data = load_data()
    os.makedirs("results", exist_ok=True)
    lines = []

    def out(text):
        print(text)
        lines.append(text)

    dead, injured, victims = total_victims(data)
    out(f"Строк в файле: {len(data)}")
    out(f"Период: {data[0]['datetime'].year} - {data[-1]['datetime'].year}")
    out(f"Погибших всего: {dead}")
    out(f"Раненых всего: {injured}")
    out(f"Пострадавших всего: {victims}")

    counts = count_by_category(data)
    cat_name, cat_count = max_category(counts)
    out(f"Самая частая категория ДТП: {cat_name} ({cat_count})")

    vic_counts = victims_by_category(data)
    vic_name, vic_value = max_category(vic_counts)
    out(f"Категория с наибольшим числом пострадавших: {vic_name} ({vic_value})")

    monthly = monthly_accidents(data)
    m = month_of_max(monthly)
    out(f"Месяц с наибольшим числом ДТП: {MONTH_NAMES[m - 1]} ({monthly[m - 1]})")
    out(f"Месяц с наименьшим числом ДТП: {MONTH_NAMES[monthly.index(min(monthly))]} "
        f"({min(monthly)})")

    stats = compare_groups(data)
    for name, s in stats.items():
        out(f"{name}: ДТП {s['accidents']}, погибло {s['dead']}, "
            f"ранено {s['injured']}, тяжесть {s['severity'] * 100:.1f}%")

    avg = average_victims_per_accident(data)
    out(f"Среднее число пострадавших на одно ДТП (своё число): {avg:.2f}")

    injured_arr, table = numpy_block(data)

    with open(ANSWERS_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\nРезультаты записаны в {ANSWERS_PATH}")


if __name__ == "__main__":
    main()
