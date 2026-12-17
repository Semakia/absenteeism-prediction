from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ModelVersion(Base):
    """One trained model version and its held-out evaluation metrics.

    A row is created on each training run: its version id, sample counts,
    held-out metrics, cross-validation comparison and ``artifact_path``.
    Exactly one row has ``is_active = True`` at a time: that is the model
    /predictions/predict uses. Keeping every version enables history and rollback.
    """

    __tablename__ = "model_versions"

    id: Mapped[int] = mapped_column(primary_key=True)
    version: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    n_train_samples: Mapped[int] = mapped_column(Integer, nullable=False)
    n_test_samples: Mapped[int] = mapped_column(Integer, nullable=False)
    accuracy: Mapped[float] = mapped_column(Float, nullable=False)
    precision: Mapped[float] = mapped_column(Float, nullable=False)
    recall: Mapped[float] = mapped_column(Float, nullable=False)
    f1_score: Mapped[float] = mapped_column(Float, nullable=False)
    roc_auc: Mapped[float] = mapped_column(Float, nullable=False)
    selected_model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    cv_folds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cv_results: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    artifact_path: Mapped[str] = mapped_column(String(500), nullable=False)
    trained_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
