from django.core.management import call_command


def test_openapi_schema_generates_without_warnings(tmp_path):
    """Guards the documented API contract: any unresolved field or view fails the build."""
    out = tmp_path / "schema.yml"
    call_command("spectacular", "--fail-on-warn", "--validate", "--file", str(out))
    schema = out.read_text(encoding="utf-8")
    for component in ("SitePayload", "HomePayload", "ServiceDetailPayload", "ProjectDetailPayload", "Image:"):
        assert component in schema
