from app.validate.stats import LeaderboardKind
from app.tg.callback.base import BackCall, BaseCall, PageCall, SearchPageCall

class StatsCall(BaseCall, prefix='stats', full_name='stats'):
    pass

class StatsBackCall(BackCall, prefix='sb', full_name='stats_back'):
    pass

class StatsPathsCall(StatsCall, prefix='sp', full_name='stats_paths'):
    pass

class StatsPageCall(PageCall, prefix='sp2', full_name='stats_page'):
    page: int
    value: str


class StatsLeaderboardCall(BaseCall, prefix='slb', full_name='stats_leaderboard'):
    kind: LeaderboardKind | None = None


class StatsQuestRankingCall(BaseCall, prefix='sqr', full_name='stats_quest_ranking'):
    weeks_ago: int = 0


class StatsSearchPageCall(SearchPageCall, prefix='sps', full_name='stats_search_page'):
    pass


class StatsSequencesCall(BaseCall, prefix='ssq', full_name='stats_sequences'):
    pass


class StatsSequencePageCall(PageCall, prefix='ssqp', full_name='stats_sequence_page'):
    sequence: int
