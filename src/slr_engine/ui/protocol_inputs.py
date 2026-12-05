"""Parse protocol form fields from the Classic interface."""


def lines(value: str) -> list[str]:
    return [line.strip() for line in value.splitlines() if line.strip()]


def parse_fields(value: str) -> list[dict]:
    result = []
    for line in lines(value):
        name, separator, kind = line.rpartition(":")
        if not separator or not name.strip() or kind.strip() not in ("text", "number", "url"):
            raise ValueError("Mỗi trường có dạng Tên:text, Tên:number hoặc Tên:url.")
        result.append({"name": name.strip(), "type": kind.strip()})
    return result


def parse_source_queries(value: str) -> dict[str, str]:
    queries = {}
    for line in lines(value):
        source, separator, query = line.partition("|")
        source, query = source.strip(), query.strip()
        if not separator or not source or not query or source in queries:
            raise ValueError("Mỗi truy vấn riêng có dạng Nguồn | Truy vấn, không lặp tên nguồn.")
        queries[source] = query
    return queries
