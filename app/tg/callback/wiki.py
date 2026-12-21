from app.tg.callback.base import BackCall, BaseCall, PageCall, SearchPageCall

class WikiCall(BaseCall, prefix='wiki', full_name='wiki'):
    id: int

class WikiBackCall(BackCall, prefix='wb', full_name='wiki_back'):
    is_all: bool | None = None

class SeqCall(WikiCall, prefix='ws', full_name='wiki_seq'):
    pass

class PathCall(WikiCall, prefix='wp', full_name='wiki_path'):
    pass

class GACall(WikiCall, prefix='wg', full_name='wiki_ga'):
    pass

class GroupCall(BaseCall, prefix='wg2', full_name='wiki_group'):
    name: str
    type: str

class WikiSearchCall(BaseCall, prefix='ws2', full_name='wiki_search'):
    type: str

class WikiMenuCall(BaseCall, prefix='wm', full_name='wiki_menu'):
    type: str

class PathsPageCall(PageCall, prefix='wpp', full_name='wiki_paths_page'):
    value: str

class GasPageCall(PathsPageCall, prefix='wgp', full_name='wiki_gas_page'):
    pass

class PathsSearchPageCall(SearchPageCall, prefix='wps', full_name='wiki_paths_search_page'):
    pass

class GasSearchPageCall(SearchPageCall, prefix='wgs', full_name='wiki_gas_search_page'):
    pass
