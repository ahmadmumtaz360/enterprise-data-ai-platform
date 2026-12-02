import pytest

from platform_app.sources import read_api, read_file, validate_batch


@pytest.mark.parametrize(
    "url", ["http://example.com/data", "https://evil.example/data", "file:///tmp/a"]
)
def test_api_url_allowlist(url):
    with pytest.raises(ValueError):
        read_api(url, {"example.com"})


def test_source_shapes(tmp_path):
    with pytest.raises(ValueError):
        validate_batch({"data": []})
    with pytest.raises(ValueError):
        validate_batch([1])
    file = tmp_path / "data.json"
    file.write_text('[{"order_id":"a"}]')
    assert read_file(str(file)) == [{"order_id": "a"}]
