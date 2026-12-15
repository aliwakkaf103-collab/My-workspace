import pytest

from app import quick_answers, wiki_ar_pageviews as wiki


def item(**changes):
    row = dict(project='ar.wikipedia', access='all-access', agent='user', granularity='monthly', timestamp='2024010100', views=265926355)
    return dict(row, **changes)


@pytest.fixture(autouse=True)
def clean_cache():
    wiki._count.cache_clear()
    yield
    wiki._count.cache_clear()


def test_route_requires_exact_gate_and_reuses_cached_result(monkeypatch):
    calls=[]
    monkeypatch.setattr(wiki.public_provider_http,'get',lambda u,p:calls.append((u,p)) or {'items':[item()]})
    cmd='arabic wikipedia monthly views: 2024-01'
    assert 'not enabled' in quick_answers.answer(cmd,provider_allowlist=frozenset({'*'}))
    assert 'not enabled' in quick_answers.answer(cmd,provider_allowlist=frozenset())
    r=quick_answers.answer(cmd,provider_allowlist=frozenset({'wiki-ar-pageviews'}))
    assert '265,926,355' in r and 'Not unique readers' in r and 'CC0' in r
    assert 'مو عدد أشخاص' in wiki.lookup('مشاهدات ويكيبيديا العربية: 2024-01')
    assert calls==[(wiki._BASE+'2024010100/2024013100',{})]


@pytest.mark.parametrize('items', [[],[item(project='en.wikipedia')],[item(agent='all-agents')],[item(access='mobile-web')],
    [item(granularity='daily')],[item(timestamp='2024020100')],[item(views=True)],[item(views=-1)],[item(),item()]])
def test_reject_mismatches_and_bad_payloads(monkeypatch,items):
    monkeypatch.setattr(wiki.public_provider_http,'get',lambda *_:{'items':items})
    from app.verified_source_reply import ProviderStatus
    result = wiki.lookup('arabic wikipedia monthly views: 2024-01')
    assert isinstance(result, ProviderStatus) and 'No verified' in result


def test_input_rejection_and_leap_month_bound(monkeypatch):
    def capture(url, params):
        assert url == wiki._BASE+'2024020100/2024022900'
        return {'items':[item(timestamp='2024020100',views=0)]}
    monkeypatch.setattr(wiki.public_provider_http,'get',capture)
    assert wiki.lookup('arabic wikipedia monthly views: 2024-02/extra') is None
    assert 'No verified' in wiki.lookup('arabic wikipedia monthly views: 2015-07')
    assert 'No verified' in wiki.lookup('arabic wikipedia monthly views: 2024-22')
    assert '2024-02 | 0' in wiki.lookup('arabic wikipedia monthly views: 2024-02')


def test_canary_toggles_off_and_isolates_to_one_authenticated_pair(monkeypatch):
    from app.verified_source_reply import provider_allowlist
    for name in ('LOOKUPS', 'ALLOWLIST', 'PILOT_TENANT_ID', 'PILOT_USER_ID'):
        monkeypatch.delenv('A30_PUBLIC_PROVIDER_' + name, raising=False)
    assert not provider_allowlist('tenant-a', 'user-a')
    env = {'LOOKUPS':'1', 'ALLOWLIST':'wiki-ar-pageviews', 'PILOT_TENANT_ID':'tenant-a', 'PILOT_USER_ID':'user-a'}
    for name, value in env.items():
        monkeypatch.setenv('A30_PUBLIC_PROVIDER_' + name, value)
    assert provider_allowlist('tenant-a', 'user-a') == frozenset({'wiki-ar-pageviews'})
    for tenant,user in [('tenant-b','user-a'), ('tenant-a','user-b'), ('tenant-a',None)]:
        assert not provider_allowlist(tenant,user)
    monkeypatch.setenv('A30_PUBLIC_PROVIDER_ALLOWLIST', 'wiki-ar-pageviews,crossref')
    assert not provider_allowlist('tenant-a','user-a')
    monkeypatch.setenv('A30_PUBLIC_PROVIDER_ALLOWLIST', 'wiki-ar-pageviews')
    monkeypatch.setenv('A30_PUBLIC_PROVIDER_LOOKUPS', '0')
    assert not provider_allowlist('tenant-a','user-a')


def test_transport_fixed_outbound_path_and_no_redirect(monkeypatch):
    from contextlib import contextmanager
    import httpx
    from app import public_provider_http as transport
    @contextmanager
    def stream(method, url, **kwargs):
        assert method == 'GET' and url == wiki._BASE + '2024010100/2024013100'
        assert kwargs['follow_redirects'] is False and kwargs['timeout'] == 6
        assert kwargs['headers']['User-Agent'].startswith('A30-public-catalog/')
        yield httpx.Response(200, json={'items':[item()]}, request=httpx.Request(method,url))
    monkeypatch.setattr(httpx,'stream',stream)
    monkeypatch.setattr(transport,'_NEXT',{})
    exact = wiki._BASE + '2024010100/2024013100'
    for url,params in ((exact,{'a':'b'}), (exact+'?page=2',{}), ('https://en.wikipedia.org/',{})):
        with pytest.raises(ValueError, match='path not permitted'):
            transport.get(url,params)
    assert transport.get(exact,{}) == {'items':[item()]}
    with pytest.raises(ValueError,match='busy'):
        transport.get(exact,{})
