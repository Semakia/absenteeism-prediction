export interface PredictionResult {
  probability: number;
  is_excessive: boolean;
  model_version: string;
}

export interface PredictionItem {
  id: number;
  employee_id: number | null;
  reason_for_absence: number;
  absence_date: string;
  input_features: Record<string, number>;
  probability: number;
  is_excessive: boolean;
  model_version: string;
  created_at: string;
}

export interface ManualEmployeeFeatures {
  transportation_expense: number;
  distance_to_work: number;
  age: number;
  daily_work_load_average: number;
  body_mass_index: number;
  education: number;
  children: number;
  pets: number;
}

interface PredictionRequestBase {
  reason_for_absence: number;
  absence_date: string;
}

export type PredictRequest = PredictionRequestBase &
  (
    | { employee_id: number; manual_features?: never }
    | { employee_id?: never; manual_features: ManualEmployeeFeatures }
  );