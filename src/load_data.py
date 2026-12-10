"""Чтение данных о ДТП Ростовской области из CSV-файла.

Источник данных: проект "Если быть точным" (tochno.st),
исходные данные - ГИБДД ("Карта ДТП").
"""
import csv
from datetime import datetime

DATA_PATH = "data/source.csv"


def load_data(path=DATA_PATH):
    """Читает CSV и возвращает список словарей с очищенными полями."""
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for raw in reader:
            # дата: отбрасываем строки, где дата не распозналась
            try:
                dt = datetime.strptime(raw["datetime"], "%Y-%m-%d %H:%M:%S")
            except (ValueError, KeyError, TypeError):
                continue
            # числа: пустые ячейки превращаем в ноль
            try:
                dead = int(raw["dead_count"] or 0)
                injured = int(raw["injured_count"] or 0)
            except (ValueError, TypeError):
                continue
            lat = raw["latitude"].strip()
            lon = raw["longitude"].strip()
            try:
                latitude = float(lat) if lat else None
                longitude = float(lon) if lon else None
            except ValueError:
                latitude = longitude = None
            rows.append({
                "category": raw["category"].strip(),
                "county": raw["county"].strip(),
                "address": raw["address"].strip(),
                "datetime": dt,
                "year": dt.year,
                "month": dt.month,
                "hour": dt.hour,
                "light": raw["light"].strip(),
                "severity": raw["severity"].strip(),
                "dead": dead,
                "injured": injured,
                # Ростов-на-Дону узнаём по началу адреса: в адресах трасс
                # тоже упоминается город, поэтому колонка county ненадёжна
                "is_rostov": raw["address"].strip().startswith("г Ростов-на-Дону"),
                "latitude": latitude,
                "longitude": longitude,
            })
    return rows


if __name__ == "__main__":
    data = load_data()
    print(f"Прочитано строк: {len(data)}")
    print(f"Первая запись: {data[0]['datetime']}, {data[0]['category']}")
