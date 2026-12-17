import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { EmployeeService } from '../../core/employee.service';
import { PredictionService } from '../../core/prediction.service';
import { PredictionsComponent } from './predictions.component';

describe('PredictionsComponent', () => {
  let fixture: ComponentFixture<PredictionsComponent>;
  let component: PredictionsComponent;
  let employeeService: jasmine.SpyObj<EmployeeService>;
  let predictionService: jasmine.SpyObj<PredictionService>;

  beforeEach(async () => {
    employeeService = jasmine.createSpyObj<EmployeeService>('EmployeeService', ['list']);
    predictionService = jasmine.createSpyObj<PredictionService>('PredictionService', [
      'list',
      'predict',
    ]);
    employeeService.list.and.returnValue(of([]));
    predictionService.list.and.returnValue(of([]));
    predictionService.predict.and.returnValue(
      of({ probability: 0.75, is_excessive: true, model_version: 'test' }),
    );

    await TestBed.configureTestingModule({
      imports: [PredictionsComponent],
      providers: [
        { provide: EmployeeService, useValue: employeeService },
        { provide: PredictionService, useValue: predictionService },
        provideRouter([]),
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(PredictionsComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('sends ad hoc feature data without an employee id', () => {
    component.setMode('manual');
    component.form.controls.reason_for_absence.setValue(15);
    component.form.controls.absence_date.setValue('2026-12-16');
    component.form.controls.manual_features.setValue({
      transportation_expense: 100,
      distance_to_work: 10,
      age: 35,
      daily_work_load_average: 250,
      body_mass_index: 24,
      education: 2,
      children: 1,
      pets: 0,
    });

    component.submit();

    expect(predictionService.predict).toHaveBeenCalledOnceWith({
      manual_features: {
        transportation_expense: 100,
        distance_to_work: 10,
        age: 35,
        daily_work_load_average: 250,
        body_mass_index: 24,
        education: 2,
        children: 1,
        pets: 0,
      },
      reason_for_absence: 15,
      absence_date: '2026-12-16',
    });
  });

  it('keeps using the selected employee in employee mode', () => {
    component.form.controls.employee_id.setValue(7);
    component.form.controls.reason_for_absence.setValue(1);
    component.form.controls.absence_date.setValue('2026-12-16');

    component.submit();

    expect(predictionService.predict).toHaveBeenCalledOnceWith({
      employee_id: 7,
      reason_for_absence: 1,
      absence_date: '2026-12-16',
    });
  });
});
