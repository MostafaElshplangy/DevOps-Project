import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, map } from 'rxjs';

export interface Category {
  id: number;
  name: string;
  description: string;
  slug: string;
  product_count: number;
  created_at: string;
  updated_at: string;
}

export interface CategoryListResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: Category[];
}

@Injectable({
  providedIn: 'root',
})
export class CategoriesService {
  private apiUrl = '/api/admin/categories/';

  constructor(private http: HttpClient) {}

  getCategories(page: number = 1, searchTerm?: string): Observable<CategoryListResponse> {
    let params = new HttpParams()
      .set('page', page.toString())
      .set('page_size', '10');

    if (searchTerm && searchTerm.trim()) {
      params = params.set('search', searchTerm.trim());
    }

    return this.http
      .get<any>(this.apiUrl, { params })
      .pipe(map((response) => response?.data ?? response));
  }

  getCategory(categoryId: number): Observable<Category> {
    return this.http
      .get<any>(`${this.apiUrl}${categoryId}/`)
      .pipe(map((response) => response?.data ?? response));
  }

  createCategory(data: {
    name: string;
    description: string;
    slug: string;
  }): Observable<{ message: string; category: Category }> {
    return this.http.post<any>(`${this.apiUrl}create/`, data);
  }

  updateCategory(
    categoryId: number,
    data: { name: string; description: string; slug: string }
  ): Observable<{ message: string; category: Category }> {
    return this.http.patch<any>(`${this.apiUrl}${categoryId}/`, data);
  }

  deleteCategory(categoryId: number): Observable<{ message: string }> {
    return this.http.delete<any>(`${this.apiUrl}${categoryId}/`);
  }
}
