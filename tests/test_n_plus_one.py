from sqlalchemy import event


def test_list_tasks_query_count(db_session, client):
    # 태그 3개씩인 할 일 5개를 만든다.
    for i in range(5):
        res = client.post("/tasks", json={"title": f"할 일 {i}", "tags": ["a", "b", "c"]})
        assert res.status_code == 201

    queries = []
    engine = db_session.get_bind()

    def count_queries(conn, cursor, statement, parameters, context, executemany):
        queries.append(statement)

    event.listen(engine, "before_cursor_execute", count_queries)
    try:
        res = client.get("/tasks")
        assert res.status_code == 200
        assert len(res.json()) == 5
    finally:
        event.remove(engine, "before_cursor_execute", count_queries)

    # 할 일 조회 1회 + 태그 즉시 로딩 1회 = 총 2개 (N+1 아님)
    assert len(queries) == 2


def test_get_task_query_count(db_session, client):
    res = client.post("/tasks", json={"title": "할 일", "tags": ["a", "b", "c"]})
    assert res.status_code == 201
    task_id = res.json()["id"]

    queries = []
    engine = db_session.get_bind()

    def count_queries(conn, cursor, statement, parameters, context, executemany):
        queries.append(statement)

    event.listen(engine, "before_cursor_execute", count_queries)
    try:
        res = client.get(f"/tasks/{task_id}")
        assert res.status_code == 200
    finally:
        event.remove(engine, "before_cursor_execute", count_queries)

    # 할 일 조회 1회 + 태그 즉시 로딩 1회 = 총 2개
    assert len(queries) == 2
