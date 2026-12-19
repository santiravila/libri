def test_safety_net_engine_points_nowhere():
    from app.infra.database import engine
    assert engine.url.port == 0