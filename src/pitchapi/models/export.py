"""Response models for the ``/exports`` namespace."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ExportDataset:
    name: str
    description: str
    columns: List[str]


@dataclass
class ExportDatasets:
    datasets: List[ExportDataset]
    formats: List[str]
    modes: List[str] = field(default_factory=list)
    cadences: List[str] = field(default_factory=list)


@dataclass
class ExportJob:
    """One export job.

    ``download_url`` is present only while the file exists, and the link is
    valid for fifteen minutes; request the job again for a fresh one.
    """

    id: str
    dataset: str
    format: str
    status: str
    created_at: str
    mode: str = "full"
    row_count: Optional[int] = None
    bytes: Optional[int] = None
    sha256: Optional[str] = None
    error: Optional[str] = None
    finished_at: Optional[str] = None
    expires_at: Optional[str] = None
    window_start: Optional[str] = None
    window_end: Optional[str] = None
    schedule_id: Optional[str] = None
    scheduled_for: Optional[str] = None
    manifest: Optional[Dict[str, Any]] = None
    download_url: Optional[str] = None
    manifest_url: Optional[str] = None


@dataclass
class ExportJobs:
    jobs: List[ExportJob]


@dataclass
class QueuedExport:
    job: ExportJob
    queue_note: Optional[str] = None


@dataclass
class ExportSchedule:
    """One recurring export.

    ``cursor_at`` is the end of the last window that finished successfully.
    ``None`` means the next run is a full seed. All times are UTC.
    """

    id: str
    dataset: str
    format: str
    mode: str
    cadence: str
    hour_utc: int
    enabled: bool
    next_run_at: str
    created_at: str
    updated_at: str
    weekday: Optional[int] = None
    day_of_month: Optional[int] = None
    filters: Optional[Dict[str, Any]] = None
    cursor_at: Optional[str] = None
    last_run_at: Optional[str] = None
    last_job_id: Optional[str] = None
    last_error: Optional[str] = None


@dataclass
class ExportSchedules:
    schedules: List[ExportSchedule]
