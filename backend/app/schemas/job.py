from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.job import JobStatus, ProcessingStage

class ProcessingJobRead(BaseModel):
    id: str
    workspace_id: str
    project_id: str
    document_id: Optional[str] = None
    version_id: Optional[str] = None
    job_type: str
    status: JobStatus
    current_stage: ProcessingStage
    stage_progress: float
    error_message: Optional[str] = None
    retry_count: int
    execution_meta: Dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @property
    def is_terminal(self) -> bool:
        """Return True if the job has reached a completed or failed state."""
        return self.status in (JobStatus.COMPLETED, JobStatus.FAILED)

    @property
    def progress_percentage(self) -> int:
        """Return bounded 0-100 integer progress percentage from stage_progress."""
        clamped = max(0.0, min(1.0, float(self.stage_progress)))
        return int(round(clamped * 100))
