export interface CartItemProduct {
  id: number;
  name: string;
  slug?: string;
  price: string;
  stock_quantity?: number;
  primary_image: {
    id: number;
    image: string;
    is_primary: boolean;
    alt_text: string;
  } | null;
}

export interface CartItem {
  id: number;
  product: CartItemProduct;
  product_name: string;
  product_price: string;
  quantity: number;
  line_subtotal: number;
  total: number;
}

export interface Cart {
  id: number;
  user: number | null;
  session_key: string | null;
  items: CartItem[];
  subtotal: number;
  tax: number;
  shipping: number;
  total: number;
  total_price: number;
  total_items: number;
  coupon_code?: string | null;
  created_at: string;
  updated_at: string;
}
