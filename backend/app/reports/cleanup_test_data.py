import asyncio
import logging
from sqlalchemy import delete
from backend.app.core.database import async_session_factory
from backend.app.models.models import (
    SessionModel, EventModel, LeadModel, AssessmentResultModel,
    ChallengeResultModel, RedirectClickModel, ShareCardModel
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def cleanup_test_data():
    """Purge all rows flagged with is_test=True across database tables."""
    if not async_session_factory:
        logger.warning("Database session factory is not configured.")
        return

    async with async_session_factory() as session:
        models = [
            RedirectClickModel,
            ShareCardModel,
            ChallengeResultModel,
            AssessmentResultModel,
            LeadModel,
            EventModel,
            SessionModel
        ]
        total_purged = 0
        for model in models:
            stmt = delete(model).where(model.is_test == True)
            res = await session.execute(stmt)
            count = res.rowcount
            total_purged += count
            logger.info("Purged %d test records from %s", count, model.__tablename__)
        
        await session.commit()
        logger.info("Test data cleanup complete. Total rows removed: %d", total_purged)

if __name__ == "__main__":
    asyncio.run(cleanup_test_data())
