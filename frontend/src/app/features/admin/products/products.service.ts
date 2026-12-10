import { Injectable } from "@angular/core";
import { HttpClient, HttpParams } from "@angular/common/http";
import { Observable, map } from "rxjs";
import { environment } from "../../../../environments/environment";

export interface Product {
  id: number;
  name: string;
  description: string;
  category: string;
  price: number;
  stock: number;
  image_url: string;
  seller?: string | null;
  created_at: string;
  is_deleted: boolean;
}

export interface ProductListResponse {
  count: number;
  next: string | null;
  previous: string | null;
  results: Product[];
}

export interface ProductCreatePayload {
  name: string;
  description: string;
  category: string;
  price: number;
  stock: number;
  image_url?: string;
}

@Injectable({ providedIn: "root" })
export class AdminProductsService {
  private apiUrl = environment.apiUrl || "";

  constructor(private http: HttpClient) {}

  getProducts(page: number = 1, search?: string): Observable<ProductListResponse> {
    let params = new HttpParams().set("page", page.toString()).set("page_size", "10");
    if (search && search.trim()) params = params.set("search", search.trim());
    return this.http.get<any>(`${this.apiUrl}/admin/products/`, { params })
      .pipe(map((response) => response?.data ?? response));
  }

  getProduct(id: number): Observable<Product> {
    return this.http.get<any>(`${this.apiUrl}/admin/products/${id}/`)
      .pipe(map((response) => response?.data ?? response));
  }

  createProduct(payload: ProductCreatePayload): Observable<Product> {
    return this.http.post<any>(`${this.apiUrl}/admin/products/create/`, payload)
      .pipe(map((response) => response?.data ?? response));
  }

  updateProduct(id: number, payload: Partial<ProductCreatePayload>): Observable<Product> {
    return this.http.patch<any>(`${this.apiUrl}/admin/products/${id}/`, payload)
      .pipe(map((response) => response?.data ?? response));
  }

  uploadProductImage(productId: number, image: File): Observable<any> {
    const formData = new FormData();
    formData.append("image", image);
    formData.append("is_primary", "true");
    formData.append("alt_text", image.name);
    return this.http.post(`${this.apiUrl}/products/${productId}/upload_image/`, formData);
  }

  deleteProduct(id: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}/admin/products/${id}/`);
  }
}