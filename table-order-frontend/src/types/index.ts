export interface Store {
  store_id: string;
  store_name: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface Table {
  id: string;
  store_id: string;
  table_number: number;
  current_session_id: string | null;
}

export interface Category {
  id: string;
  store_id: string;
  name: string;
  display_order: number;
  is_default: boolean;
}

export interface Menu {
  id: string;
  store_id: string;
  category_id: string;
  name: string;
  price: number;
  description: string | null;
  image_path: string | null;
  is_recommended: boolean;
  recommended_order: number | null;
  display_order: number;
  is_sold_out: boolean;
}

export interface OrderItem {
  id: string;
  menu_id: string;
  menu_name: string;
  quantity: number;
  unit_price: number;
  status: string;
}

export interface Order {
  id: string;
  store_id: string;
  table_id: string;
  session_id: string;
  order_number: number;
  status: string;
  total_amount: number;
  created_at: string;
  items: OrderItem[];
}

export interface StaffCall {
  id: string;
  store_id: string;
  table_id: string;
  session_id: string;
  status: string;
  called_at: string;
  confirmed_at: string | null;
}

export interface CartItem {
  menu_id: string;
  menu_name: string;
  price: number;
  quantity: number;
  image_path: string | null;
}

export interface OrderHistoryGroup {
  id: string;
  store_id: string;
  table_id: string;
  session_id: string;
  total_amount: number;
  session_started_at: string;
  session_ended_at: string;
  items: OrderHistoryItem[];
}

export interface OrderHistoryItem {
  id: string;
  order_number: number;
  menu_name: string;
  quantity: number;
  unit_price: number;
  order_total: number;
  ordered_at: string;
}
