from typing import Literal


LeaderboardKind = Literal[
    'orgs', 'org_members', 'streak', 'authors', 'questions',
    'quiz_rating', 'messages', 'message_points', 'answer_points', 'question_author_points',
    'total_points', 'questions_created', 'answers_overall.total',
    'answers_overall.correct', 'answers_overall.incorrect', 'answers_overall.longest_streak',
    'longest_activity_streak', 'achievement_points_earned', 'activity_points',
]
