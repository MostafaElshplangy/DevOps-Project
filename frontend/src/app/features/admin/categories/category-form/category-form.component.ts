import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Category, CategoriesService } from '../categories.service';

@Component({
  selector: 'app-category-form',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './category-form.component.html',
  styleUrls: ['./category-form.component.scss'],
})
export class CategoryFormComponent implements OnInit {
  @Input() mode: 'create' | 'edit' = 'create';
  @Input() category: Category | null = null;
  @Output() formSubmitted = new EventEmitter<void>();
  @Output() formCancelled = new EventEmitter<void>();

  form!: FormGroup;
  loading = false;
  errorMessage = '';
  imagePreview: string | null = null;
  selectedImageFile: File | null = null;

  constructor(private fb: FormBuilder, private categoriesService: CategoriesService) {}

  ngOnInit(): void {
    this.form = this.fb.group({
      name: ['', [Validators.required, Validators.minLength(2)]],
      description: ['', [Validators.required, Validators.minLength(10)]],
    });
    if (this.mode === 'edit' && this.category) {
      this.form.patchValue({ name: this.category.name, description: this.category.description });
      this.imagePreview = this.category.image || null;
    }
  }

  onImageChange(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    if (!file) return;
    if (!file.type.startsWith('image/')) {
      this.errorMessage = 'Choose a valid image file.';
      input.value = '';
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      this.errorMessage = 'Image size must be 5 MB or less.';
      input.value = '';
      return;
    }
    this.errorMessage = '';
    this.selectedImageFile = file;
    const reader = new FileReader();
    reader.onload = (e) => this.imagePreview = e.target?.result as string;
    reader.readAsDataURL(file);
  }

  onSubmit(): void {
    if (this.form.invalid) {
      Object.keys(this.form.controls).forEach((key) => this.form.get(key)?.markAsTouched());
      return;
    }

    this.loading = true;
    this.errorMessage = '';
    const payload = new FormData();
    payload.append('name', this.form.value.name.trim());
    payload.append('description', this.form.value.description.trim());
    if (this.selectedImageFile) payload.append('image', this.selectedImageFile);

    const request = this.mode === 'create'
      ? this.categoriesService.createCategory(payload)
      : this.categoriesService.updateCategory(this.category!.id, payload);

    request.subscribe({
      next: () => {
        this.loading = false;
        this.formSubmitted.emit();
      },
      error: (error) => {
        this.loading = false;
        this.errorMessage = error.error?.message || 'Failed to save category. Please try again.';
      },
    });
  }

  onCancel(): void { this.formCancelled.emit(); }

  getErrorMessage(fieldName: string): string {
    const control = this.form.get(fieldName);
    if (!control || !control.errors || !control.touched) return '';
    if (control.hasError('required')) return `${fieldName} is required`;
    if (control.hasError('minlength')) return `${fieldName} must be at least ${control.getError('minlength').requiredLength} characters`;
    return '';
  }

  get formTitle(): string { return this.mode === 'create' ? 'Add new category' : 'Edit category'; }
  get submitButtonText(): string { return this.mode === 'create' ? 'Create category' : 'Save changes'; }
}