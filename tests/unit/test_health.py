from immigration_sim import health_status


def test_health_status_reports_healthy_service():
    assert health_status() == {
        "status": "ok",
        "service": "Australian Immigration Simulator",
    }

