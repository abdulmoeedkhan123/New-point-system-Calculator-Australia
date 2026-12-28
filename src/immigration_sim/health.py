"""Application health reporting."""


def health_status() -> dict[str, str]:
    """Return the application-level health status."""
    return {
        "status": "ok",
        "service": "Australian Immigration Simulator",
    }

