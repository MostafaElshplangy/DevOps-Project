import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Product, AdminProductsService } from '../products.service';
import { CategoriesService, Category } from '../../categories/categories.service';

@Component({
  selector: 'app-product-form',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './product-form.component.html',
  styleUrls: ['./product-form.component.scss'],
})
export class ProductFormComponent implements OnInit {
  @Input() mode: 'create' | 'edit' = 'create';
  @Input() product: Product | null = null;
  @Output() formSubmitted = new EventEmitter<void>();
  @Output() formCancelled = new EventEmitter<void>();

  form!: FormGroup;
  loading = false;
  imagePreview: string | null = null;
  selectedImageFile: File | null = null;
  errorMessage = '';
  categories: Category[] = [];

  constructor(
    private fb: FormBuilder,
    private productsService: AdminProductsService,
    private categoriesService: CategoriesService
  ) {}

  ngOnInit(): void {
    this.initializeForm();
    this.loadCategories();
    if (this.mode === 'edit' && this.product) this.populateForm();
  }

  private loadCategories(): void {
    this.categoriesService.getCategories(1).subscribe({
      next: (response) => this.categories = response.results || [],
      error: () => this.errorMessage = 'Could not load categories. Please refresh and try again.',
    });
  }

  private initializeForm(): void {
    this.form = this.fb.group({
      name: ['', [Validators.required, Validators.minLength(3)]],
      description: ['', [Validators.required, Validators.minLength(10)]],
      category: ['', Validators.required],
      price: ['', [Validators.required, Validators.min(0.01)]],
      stock: ['', [Validators.required, Validators.min(0)]],
    });
  }

  private populateForm(): void {
    if (!this.product) return;
    this.form.patchValue({
      name: this.product.name,
      description: this.product.description,
      category: this.product.category,
      price: this.product.price,
      stock: this.product.stock,
    });
    this.imagePreview = this.product.image_url || null;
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
    const payload = {
      name: this.form.value.name,
      description: this.form.value.description,
      category: this.form.value.category,
      price: Number(this.form.value.price),
      stock: Number(this.form.value.stock),
    };

    const request = this.mode === 'edit' && this.product
      ? this.productsService.updateProduct(this.product.id, payload)
      : this.productsService.createProduct(payload);

    request.subscribe({
      next: (savedProduct) => {
        if (this.selectedImageFile && savedProduct?.id) {
          this.productsService.uploadProductImage(savedProduct.id, this.selectedImageFile).subscribe({
            next: () => this.finishSave(),
            error: () => {
              this.mode = 'edit';
              this.product = savedProduct;
              this.loading = false;
              this.errorMessage = 'Product details were saved, but the image upload failed. Try saving again to retry the image.';
            },
          });
          return;
        }
        this.finishSave();
      },
      error: (error) => {
        this.loading = false;
        this.errorMessage = error.error?.detail || error.error?.message || 'Failed to save product. Please try again.';
      },
    });
  }

  private finishSave(): void {
    this.loading = false;
    this.formSubmitted.emit();
  }

  onCancel(): void { this.formCancelled.emit(); }

  getErrorMessage(fieldName: string): string {
    const control = this.form.get(fieldName);
    if (!control || !control.errors || !control.touched) return '';
    if (control.hasError('required')) return `${this.formatLabel(fieldName)} is required`;
    if (control.hasError('minlength')) return `${this.formatLabel(fieldName)} must be at least ${control.getError('minlength').requiredLength} characters`;
    if (control.hasError('min')) return `${this.formatLabel(fieldName)} must be greater than or equal to ${control.getError('min').min}`;
    return '';
  }

  private formatLabel(fieldName: string): string {
    return fieldName.charAt(0).toUpperCase() + fieldName.slice(1).replace(/_/g, ' ');
  }

  get formTitle(): string { return this.mode === 'create' ? 'Add new product' : 'Edit product'; }
  get submitButtonText(): string { return this.mode === 'create' ? 'Create product' : 'Save changes'; }
}