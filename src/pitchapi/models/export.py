"""Response models for the ``/exports`` namespace."""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class ExportDataset:
    name: str
    description: str
    columns: List[str]


@dataclass
class ExportDatasets:
    datasets: List[ExportDataset]
    formats: List[str]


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
    row_count: Optional[int] = None
    bytes: Optional[int] = None
    sha256: Optional[str] = None
    error: Optional[str] = None
    finished_at: Optional[str] = None
    expires_at: Optional[str] = None
    download_url: Optional[str] = None


@dataclass
class ExportJobs:
    jobs: List[ExportJob]


@dataclass
class QueuedExport:
    job: ExportJob
    queue_note: Optional[str] = None
