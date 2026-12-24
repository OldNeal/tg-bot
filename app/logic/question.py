from app.exception.question import QuestionRandomExhaustedError
from app.logic.base import BaseLogic
from app.logic.utils import class_decor
from app.validate.core import BaseExceptionResponse
from app.core.schemas import QueryQuestionUpdate


class VisibilityUpdate(QueryQuestionUpdate):
    def model_dump(self, **kwargs):
        kwargs['exclude_unset'] = True
        return super().model_dump(**kwargs)


@class_decor
class QuestionLogic(BaseLogic):
    async def manage_question(self, question_id: int, action: str, *, moderator: bool = False):
        headers = self.admin_headers(is_admin=True) if moderator else {}
        if action == 'delete':
            return await self.client.question_delete(question_id=question_id, headers=headers)
        query = VisibilityUpdate(question=self.schemas.QuestionUpdate(
            question_id=question_id, is_hidden=action == 'hide'))
        return await self.client.question_update(query, headers=headers)

    async def similar(self, value: str, limit: int = 5):
        return await self.client.question_similar(value=value, limit=limit)

    async def create(self, question):
        return await self.client.question_create(question)

    async def update(self, question, *, user_id: int):
        return await self.client.question_update(question, headers={'user_id': str(user_id)})

    async def mine(self, page: int = 0):
        return await self.client.question_my(
            page=page,
            per_page=10,
        )

    async def created_count(self):
        return (await self.client.question_author_count(author_user_id=self.user_id)).count

    async def author(self, question_id: int):
        return await self.client.question_author(
            question_id=question_id, headers=self.admin_headers(is_admin=True),
        )

    async def statistics(self, question_id: int):
        return await self.client.question_statistics(
            question_id,
        )

    async def user_statistics(self):
        return await self.client.question_user_statistics()

    async def limits(self):
        return await self.client.question_limit()

    async def random_question(self):
        result = await self.client.question_random()
        if (
            isinstance(result, BaseExceptionResponse)
            and result.status_code == QuestionRandomExhaustedError.status_code
        ):
            raise QuestionRandomExhaustedError()
        return result

    async def answer(self, question_id: int, answer_id: int):
        return await self.client.question_answer(
            question_id,
            answer_id,
        )

    async def answer_incorrect(self, question_id: int):
        return await self.client.question_answer_incorrect(
            question_id,
        )
