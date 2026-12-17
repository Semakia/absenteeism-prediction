import { DecimalPipe } from '@angular/common';
import { Component, OnInit, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';

import { EmployeeService } from '../../core/employee.service';
import { PredictionService } from '../../core/prediction.service';
import { Employee } from '../../core/models/employee.models';
import { PredictionItem, PredictionResult } from '../../core/models/prediction.models';

@Component({
  selector: 'app-predictions',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink, DecimalPipe],
  templateUrl: './predictions.component.html',
  styleUrl: './predictions.component.css',
})
export class PredictionsComponent implements OnInit {
  private fb = inject(FormBuilder);
  private employeeService = inject(EmployeeService);
  private predictionService = inject(PredictionService);

  employees = signal<Employee[]>([]);
  recent = signal<PredictionItem[]>([]);
  result = signal<PredictionResult | null>(null);
  mode = signal<'employee' | 'manual'>('employee');
  loading = signal(true);
  saving = signal(false);
  error = signal<string | null>(null);
  employeeLoadError = signal<string | null>(null);

  form = this.fb.group({
    employee_id: [null as number | null, Validators.required],
    reason_for_absence: [26, [Validators.required, Validators.min(0), Validators.max(28)]],
    absence_date: ['', Validators.required],
    manual_features: this.fb.nonNullable.group({
      transportation_expense: [0, [Validators.required, Validators.min(0)]],
      distance_to_work: [0, [Validators.required, Validators.min(0)]],
      age: [35, [Validators.required, Validators.min(16), Validators.max(100)]],
      daily_work_load_average: [0, [Validators.required, Validators.min(0)]],
      body_mass_index: [0, [Validators.required, Validators.min(0)]],
      education: [1, [Validators.required, Validators.min(0), Validators.max(4)]],
      children: [0, [Validators.required, Validators.min(0)]],
      pets: [0, [Validators.required, Validators.min(0)]],
    }),
  });

  ngOnInit(): void {
    this.employeeService.list().subscribe({
      next: (list) => {
        this.employees.set(list);
        this.loading.set(false);
      },
      error: () => {
        this.employeeLoadError.set('Impossible de charger les employés.');
        this.loading.set(false);
      },
    });
    this.loadRecent();
  }

  /** Recharge l'historique (appelé au démarrage et après chaque prédiction). */
  loadRecent(): void {
    this.predictionService.list(20).subscribe({
      next: (list) => this.recent.set(list),
      error: () => {},
    });
  }

  setMode(mode: 'employee' | 'manual'): void {
    this.mode.set(mode);
    const employeeId = this.form.controls.employee_id;
    if (mode === 'employee') {
      employeeId.addValidators(Validators.required);
    } else {
      employeeId.removeValidators(Validators.required);
    }
    employeeId.updateValueAndValidity();
    this.error.set(null);
    this.result.set(null);
  }

  canSubmit(): boolean {
    if (
      this.saving() ||
      this.form.controls.reason_for_absence.invalid ||
      this.form.controls.absence_date.invalid
    ) {
      return false;
    }

    return this.mode() === 'employee'
      ? !this.loading() &&
          !this.employeeLoadError() &&
          this.form.controls.employee_id.valid
      : this.form.controls.manual_features.valid;
  }

  submit(): void {
    if (
      this.form.controls.reason_for_absence.invalid ||
      this.form.controls.absence_date.invalid ||
      (this.mode() === 'employee' && this.form.controls.employee_id.invalid) ||
      (this.mode() === 'manual' && this.form.controls.manual_features.invalid)
    ) {
      return;
    }
    this.saving.set(true);
    this.error.set(null);
    this.result.set(null);
    const v = this.form.getRawValue();
    const request =
      this.mode() === 'employee'
        ? {
            employee_id: v.employee_id!,
            reason_for_absence: v.reason_for_absence!,
            absence_date: v.absence_date!,
          }
        : {
            manual_features: v.manual_features,
            reason_for_absence: v.reason_for_absence!,
            absence_date: v.absence_date!,
          };
    this.predictionService.predict(request)
      .subscribe({
        next: (r) => {
          this.result.set(r);
          this.saving.set(false);
          this.loadRecent();
        },
        error: () => {
          this.error.set('La prédiction a échoué.');
          this.saving.set(false);
        },
      });
  }

  /** Nom lisible d'un employé à partir de son id (pour l'historique). */
  employeeName(id: number | null): string {
    if (id == null) {
      return 'Saisie manuelle';
    }
    const e = this.employees().find((x) => x.id === id);
    return e ? `${e.first_name} ${e.last_name}` : `#${id}`;
  }
}