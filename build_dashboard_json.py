"""Write the definition of the Bookings per City dashboard to bookings_per_city.lvdash.json."""

import json


def text(name, lines, y):
    return {
        "widget": {"name": name, "multilineTextboxSpec": {"lines": lines}},
        "position": {"x": 0, "y": y, "width": 12, "height": 1},
    }


def widget(name, dataset, fields, spec, x, y, width, height, disaggregated=True):
    query = {
        "datasetName": dataset,
        "fields": [{"name": n, "expression": e} for n, e in fields],
        "disaggregated": disaggregated,
    }
    return {
        "widget": {"name": name, "queries": [{"name": "main_query", "query": query}], "spec": spec},
        "position": {"x": x, "y": y, "width": width, "height": height},
    }


def counter(name, title, field, expression, x, number_format=None):
    value = {"fieldName": field, "displayName": title}
    if number_format:
        value["format"] = number_format
    spec = {
        "version": 2,
        "widgetType": "counter",
        "encodings": {"value": value},
        "frame": {"showTitle": True, "title": title},
    }
    return widget(name, "ds_cities", [(field, expression)], spec, x, 2, 4, 3, disaggregated=False)


columns = [("city", "City"), ("country", "Country"), ("booking_count", "Bookings")]

dashboard = {
    "datasets": [
        {
            "name": "ds_cities",
            "displayName": "Bookings per city",
            "queryLines": [
                "SELECT city, country, booking_count ",
                "FROM bookings_per_city ",
                "ORDER BY booking_count DESC, city",
            ],
        },
        {
            "name": "ds_top10",
            "displayName": "Top 10 cities",
            "queryLines": [
                "SELECT city, booking_count ",
                "FROM bookings_per_city ",
                "ORDER BY booking_count DESC, city ",
                "LIMIT 10",
            ],
        },
    ],
    "pages": [
        {
            "name": "overview",
            "displayName": "Overview",
            "pageType": "PAGE_TYPE_CANVAS",
            "layoutVersion": "GRID_V1",
            "layout": [
                text("title", ["## Bookings per City"], 0),
                text("subtitle", ["Bookings counted by the city of the booking's airport"], 1),
                counter("total-bookings", "Total bookings", "sum(booking_count)", "SUM(`booking_count`)", 0),
                counter("city-count", "Cities", "count(city)", "COUNT(`city`)", 4),
                counter(
                    "average-bookings",
                    "Average bookings per city",
                    "avg(booking_count)",
                    "AVG(`booking_count`)",
                    8,
                    {"type": "number", "decimalPlaces": {"type": "max", "places": 1}},
                ),
                widget(
                    "top-cities",
                    "ds_top10",
                    [("city", "`city`"), ("booking_count", "`booking_count`")],
                    {
                        "version": 3,
                        "widgetType": "bar",
                        "encodings": {
                            "x": {"fieldName": "booking_count", "displayName": "Bookings", "scale": {"type": "quantitative"}},
                            "y": {"fieldName": "city", "displayName": "City", "scale": {"type": "categorical", "sort": {"by": "x-reversed"}}},
                            "label": {"show": True},
                        },
                        "frame": {"showTitle": True, "title": "Top 10 cities by bookings"},
                    },
                    0, 5, 12, 7,
                ),
                widget(
                    "all-cities",
                    "ds_cities",
                    [(f, f"`{f}`") for f, _ in columns],
                    {
                        "version": 2,
                        "widgetType": "table",
                        "encodings": {"columns": [{"fieldName": f, "displayName": d} for f, d in columns]},
                        "frame": {"showTitle": True, "title": "All cities"},
                    },
                    0, 12, 12, 8,
                ),
            ],
        }
    ],
}

with open("bookings_per_city.lvdash.json", "w") as out:
    json.dump(dashboard, out, indent=2)
