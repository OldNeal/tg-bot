from app.tg.callback.base import BackCall, BaseCall, PageCall

class StatsCall(BaseCall, prefix='stats', full_name='stats'):
    pass

class StatsBackCall(BackCall, prefix='sb', full_name='stats_back'):
    pass

class StatsPathsCall(StatsCall, prefix='sp', full_name='stats_paths'):
    pass

class StatsPageCall(PageCall, prefix='sp2', full_name='stats_page'):
    page: int
    value: str