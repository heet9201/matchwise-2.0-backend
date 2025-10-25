"""
Comparison Service
"""

import uuid
from datetime import datetime
from typing import Dict, List, Optional
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.comparison import Comparison
from app.models.result import Result
from app.models.document import Document
from app.services.upload_service import UploadService
from app.core.ai_engine.universal_matcher import UniversalMatcher
from app.core.document_processing.document_normalizer import DocumentNormalizer


class ComparisonService:
    """Service for managing comparisons"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.upload_service = UploadService(db)
        self.matcher = UniversalMatcher()
        self.normalizer = DocumentNormalizer()
    
    async def create_comparison(
        self,
        user_document_id: str,
        user_id: str,
        domain_type: str,
        comparison_type: str,
        custom_weights: Optional[Dict[str, float]] = None
    ) -> Comparison:
        """Create a new comparison session"""
        
        # Get user document
        user_document = await self.upload_service.get_document(
            user_document_id, 
            user_id
        )
        
        if not user_document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        if not user_document.detected_type:
            raise HTTPException(
                status_code=400,
                detail="Document must be analyzed before comparison"
            )
        
        if not user_document.extracted_fields:
            raise HTTPException(
                status_code=400,
                detail="Document must have extracted fields"
            )
        
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Create comparison record
        comparison = Comparison(
            user_id=user_id,
            session_id=session_id,
            user_document_id=user_document_id,
            domain_type=domain_type,
            comparison_type=comparison_type,
            user_attributes=user_document.extracted_fields,
            custom_weights=custom_weights or {},
            status='pending'
        )
        
        self.db.add(comparison)
        await self.db.commit()
        await self.db.refresh(comparison)
        
        return comparison
    
    async def add_comparison_items(
        self,
        comparison_id: str,
        user_id: str,
        items: List[Dict]
    ) -> int:
        """Add items to compare"""
        
        # Get comparison
        comparison = await self._get_comparison(comparison_id, user_id)
        
        # Parse items and store them
        comparison_items = comparison.comparison_items or []
        
        for item in items:
            # Check if item is a document ID or raw data
            if "document_id" in item:
                # Load document
                doc = await self.upload_service.get_document(
                    item["document_id"],
                    user_id
                )
                if doc and doc.extracted_fields:
                    comparison_items.append({
                        "id": str(doc.id),
                        "type": "document",
                        "attributes": doc.extracted_fields,
                        "metadata": {
                            "filename": doc.filename,
                            "detected_type": doc.detected_type
                        }
                    })
            elif "attributes" in item:
                # Direct attributes
                item_id = str(uuid.uuid4())
                comparison_items.append({
                    "id": item_id,
                    "type": "direct",
                    "attributes": item["attributes"],
                    "metadata": item.get("metadata", {})
                })
        
        # Update comparison
        comparison.comparison_items = comparison_items
        await self.db.commit()
        await self.db.refresh(comparison)
        
        return len(comparison_items)
    
    async def run_analysis(
        self,
        comparison_id: str,
        user_id: str
    ) -> Comparison:
        """Run AI analysis on comparison"""
        
        # Get comparison
        comparison = await self._get_comparison(comparison_id, user_id)
        
        if not comparison.comparison_items:
            raise HTTPException(
                status_code=400,
                detail="No items to compare"
            )
        
        # Update status to processing
        comparison.status = 'processing'
        await self.db.commit()
        
        try:
            # Prepare data for matching
            user_attrs = comparison.user_attributes
            options = [
                {
                    "id": item["id"],
                    "attributes": item["attributes"]
                }
                for item in comparison.comparison_items
            ]
            
            # Run batch matching
            match_results = self.matcher.batch_match(
                user_profile=user_attrs,
                options=options,
                domain=comparison.domain_type,
                custom_weights=comparison.custom_weights
            )
            
            # Create result records
            for idx, result in enumerate(match_results["matches"]):
                result_record = Result(
                    comparison_id=comparison.id,
                    item_index=idx,
                    item_data=comparison.comparison_items[idx],
                    overall_score=result["overall_score"],
                    match_quality=result["match_quality"],
                    matching_factors=result["matching_factors"],
                    non_matching_factors=result["non_matching_factors"],
                    ai_recommendation=result["ai_recommendation"],
                    confidence=result["confidence"]
                )
                self.db.add(result_record)
            
            # Update comparison
            comparison.status = 'completed'
            comparison.completed_at = datetime.now()
            
            await self.db.commit()
            await self.db.refresh(comparison)
            
            return comparison
            
        except Exception as e:
            comparison.status = 'failed'
            await self.db.commit()
            raise HTTPException(
                status_code=500,
                detail=f"Analysis failed: {str(e)}"
            )
    
    async def get_status(
        self,
        comparison_id: str,
        user_id: str
    ) -> Dict:
        """Get comparison status"""
        
        comparison = await self._get_comparison(comparison_id, user_id)
        
        total_items = len(comparison.comparison_items or [])
        
        # Count analyzed items (results)
        result_query = select(Result).where(Result.comparison_id == comparison.id)
        result_exec = await self.db.execute(result_query)
        analyzed_items = len(result_exec.scalars().all())
        
        progress = (analyzed_items / total_items * 100) if total_items > 0 else 0
        
        return {
            "comparison_id": str(comparison.id),
            "status": comparison.status,
            "progress": progress,
            "items_analyzed": analyzed_items,
            "total_items": total_items,
            "current_item": None  # Could track this in real-time
        }
    
    async def get_results(
        self,
        comparison_id: str,
        user_id: str
    ) -> Dict:
        """Get comparison results"""
        
        comparison = await self._get_comparison(comparison_id, user_id)
        
        if comparison.status != 'completed':
            raise HTTPException(
                status_code=400,
                detail="Comparison not completed yet"
            )
        
        # Get results
        result_query = (
            select(Result)
            .where(Result.comparison_id == comparison.id)
            .order_by(Result.overall_score.desc())
        )
        result_exec = await self.db.execute(result_query)
        results = result_exec.scalars().all()
        
        return {
            "comparison_id": str(comparison.id),
            "session_id": comparison.session_id,
            "domain_type": comparison.domain_type,
            "status": comparison.status,
            "results": [
                {
                    "item_id": str(result.id),
                    "item_index": result.item_index,
                    "overall_score": result.overall_score,
                    "match_quality": result.match_quality,
                    "matching_factors": result.matching_factors,
                    "non_matching_factors": result.non_matching_factors,
                    "ai_recommendation": result.ai_recommendation,
                    "confidence": result.confidence
                }
                for result in results
            ],
            "total_results": len(results),
            "completed_at": comparison.completed_at
        }
    
    async def record_swipe(
        self,
        comparison_id: str,
        user_id: str,
        item_id: str,
        action: str
    ) -> Dict:
        """Record user swipe action"""
        
        # Get comparison
        comparison = await self._get_comparison(comparison_id, user_id)
        
        # Find result
        result_query = select(Result).where(
            Result.comparison_id == comparison.id,
            Result.id == item_id
        )
        result_exec = await self.db.execute(result_query)
        result = result_exec.scalar_one_or_none()
        
        if not result:
            raise HTTPException(status_code=404, detail="Result not found")
        
        # Update swipe action
        result.swipe_action = action
        await self.db.commit()
        await self.db.refresh(result)
        
        return {
            "comparison_id": str(comparison.id),
            "item_id": str(result.id),
            "action": action,
            "recorded_at": datetime.now()
        }
    
    async def _get_comparison(
        self,
        comparison_id: str,
        user_id: str
    ) -> Comparison:
        """Get comparison by ID"""
        query = select(Comparison).where(
            Comparison.id == comparison_id,
            Comparison.user_id == user_id
        )
        result = await self.db.execute(query)
        comparison = result.scalar_one_or_none()
        
        if not comparison:
            raise HTTPException(status_code=404, detail="Comparison not found")
        
        return comparison
