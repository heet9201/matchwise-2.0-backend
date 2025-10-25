"""
Result Service
"""

from typing import List, Optional, Dict
from datetime import datetime
from fastapi import HTTPException
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.result import Result
from app.models.comparison import Comparison


class ResultService:
    """Service for managing results"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_shortlist(
        self,
        user_id: str,
        filter_by: Optional[str] = None
    ) -> List[Result]:
        """Get shortlisted items"""
        
        # Build query
        query = (
            select(Result)
            .join(Comparison)
            .where(
                and_(
                    Comparison.user_id == user_id,
                    Result.swipe_action.in_(['shortlist', 'super_like'])
                )
            )
            .order_by(Result.created_at.desc())
        )
        
        # Apply filter if provided
        if filter_by:
            query = query.where(Comparison.domain_type == filter_by)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_history(
        self,
        user_id: str,
        page: int = 1,
        page_size: int = 10
    ) -> tuple[List[Dict], int]:
        """Get comparison history"""
        
        # Get total count
        count_query = select(Comparison).where(Comparison.user_id == user_id)
        count_result = await self.db.execute(count_query)
        total = len(count_result.all())
        
        # Get paginated history
        offset = (page - 1) * page_size
        query = (
            select(Comparison)
            .where(Comparison.user_id == user_id)
            .order_by(Comparison.created_at.desc())
            .limit(page_size)
            .offset(offset)
        )
        result = await self.db.execute(query)
        comparisons = result.scalars().all()
        
        # Get item counts and top scores for each comparison
        history_items = []
        for comp in comparisons:
            # Count items
            items_compared = len(comp.comparison_items or [])
            
            # Get top score
            top_score_query = (
                select(Result)
                .where(Result.comparison_id == comp.id)
                .order_by(Result.overall_score.desc())
                .limit(1)
            )
            top_result = await self.db.execute(top_score_query)
            top_score_result = top_result.scalar_one_or_none()
            top_score = top_score_result.overall_score if top_score_result else None
            
            history_items.append({
                "id": str(comp.id),
                "comparison_id": str(comp.id),
                "session_id": comp.session_id,
                "domain_type": comp.domain_type,
                "items_compared": items_compared,
                "top_score": top_score,
                "status": comp.status,
                "created_at": comp.created_at,
                "completed_at": comp.completed_at
            })
        
        return history_items, total
    
    async def get_result_detail(
        self,
        result_id: str,
        user_id: str
    ) -> Result:
        """Get detailed result"""
        
        query = (
            select(Result)
            .join(Comparison)
            .where(
                and_(
                    Result.id == result_id,
                    Comparison.user_id == user_id
                )
            )
        )
        result = await self.db.execute(query)
        result_obj = result.scalar_one_or_none()
        
        if not result_obj:
            raise HTTPException(status_code=404, detail="Result not found")
        
        return result_obj
    
    async def export_result(
        self,
        result_id: str,
        user_id: str,
        format: str = "pdf",
        include_details: bool = True
    ) -> Dict:
        """Export result (placeholder - implement actual export logic)"""
        
        # Get result
        result = await self.get_result_detail(result_id, user_id)
        
        # TODO: Implement actual export logic
        # For now, return a placeholder
        
        return {
            "result_id": str(result.id),
            "format": format,
            "download_url": f"/api/v1/exports/{result_id}.{format}",
            "expires_at": datetime.now()
        }
