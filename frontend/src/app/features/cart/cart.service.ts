import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { map } from 'rxjs/operators';
import { environment } from '../../../environments/environment';
import { Cart } from '../../shared/models/cart.model';

interface CartResponse {
  success: boolean;
  data: Cart;
}

@Injectable({
  providedIn: 'root'
})
export class CartService {
  private apiUrl = `${environment.apiUrl}/cart`;

  constructor(private http: HttpClient) {}

  private unwrap<T>(source: Observable<{ data: T }>): Observable<T> {
    return source.pipe(map((response) => response.data));
  }

  getCart(): Observable<Cart> {
    return this.unwrap(this.http.get<CartResponse>(`${this.apiUrl}/`));
  }

  addToCart(productId: number, quantity: number = 1): Observable<Cart> {
    return this.unwrap(
      this.http.post<CartResponse>(`${this.apiUrl}/items/`, {
        product_id: productId,
        quantity,
      })
    );
  }

  updateCartItem(itemId: number, quantity: number): Observable<Cart> {
    return this.unwrap(
      this.http.patch<CartResponse>(`${this.apiUrl}/items/${itemId}/`, { quantity })
    );
  }

  removeCartItem(itemId: number): Observable<Cart> {
    return this.unwrap(this.http.delete<CartResponse>(`${this.apiUrl}/items/${itemId}/`));
  }

  clearCart(): Observable<Cart> {
    return this.unwrap(this.http.delete<CartResponse>(`${this.apiUrl}/clear/`));
  }
}
