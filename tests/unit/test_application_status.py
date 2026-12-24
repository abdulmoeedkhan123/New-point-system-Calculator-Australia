from immigration_sim import get_application_status


def test_application_status_contains_expected_fields() -> None:
    status = get_application_status()

    assert status["name"] == "Australian Immigration Simulator"
    assert status["status"] == "Initial Development"
    assert status["package_version"]
