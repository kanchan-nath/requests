from requests.cookies import RequestsCookieJar


def test_multiple_domains_is_false_for_cookies_on_same_domain():
    jar = RequestsCookieJar()
    jar.set("first", "1", domain="example.com")
    jar.set("second", "2", domain="example.com")

    assert jar.multiple_domains() is False


def test_multiple_domains_is_true_for_cookies_on_distinct_domains():
    jar = RequestsCookieJar()
    jar.set("first", "1", domain="example.com")
    jar.set("second", "2", domain="other.com")

    assert jar.multiple_domains() is True


def test_multiple_domains_is_false_for_a_single_cookie():
    jar = RequestsCookieJar()
    jar.set("first", "1", domain="example.com")

    assert jar.multiple_domains() is False

