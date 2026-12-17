export interface ReasonGroupBreakdown {
  reason_group: number;
  count: number;
}

export interface MonthlyAverage {
  month: number;
  average_hours: number;
}

export interface CrossValidationMetrics {
  accuracy_mean: number;
  accuracy_std: number;
  precision_mean: number;
  precision_std: number;
  recall_mean: number;
  recall_std: number;
  f1_score_mean: number;
  f1_score_std: number;
  roc_auc_mean: number;
  roc_auc_std: number;
}

export interface ModelInfo {
  version: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
  trained_at: string;
  selected_model?: string | null;
  cv_folds?: number | null;
  cv_results?: Record<string, CrossValidationMetrics> | null;
}

export interface DashboardStats {
  total_employees: number;
  total_predictions: number;
  total_absence_records: number;
  excessive_rate: number;
  reason_breakdown: ReasonGroupBreakdown[];
  monthly_average_hours: MonthlyAverage[];
  active_model: ModelInfo | null;
}