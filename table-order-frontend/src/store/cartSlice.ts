import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type { CartItem } from '../types';

interface CartState { items: CartItem[]; }

const saved = localStorage.getItem('cart');
const initialState: CartState = { items: saved ? JSON.parse(saved) : [] };

function persist(items: CartItem[]) {
  localStorage.setItem('cart', JSON.stringify(items));
}

const cartSlice = createSlice({
  name: 'cart',
  initialState,
  reducers: {
    addToCart(state, action: PayloadAction<CartItem>) {
      const existing = state.items.find((i) => i.menu_id === action.payload.menu_id);
      if (existing) {
        existing.quantity += action.payload.quantity;
      } else {
        state.items.push(action.payload);
      }
      persist(state.items);
    },
    updateQuantity(state, action: PayloadAction<{ menu_id: string; quantity: number }>) {
      const item = state.items.find((i) => i.menu_id === action.payload.menu_id);
      if (item) {
        item.quantity = action.payload.quantity;
        if (item.quantity <= 0) {
          state.items = state.items.filter((i) => i.menu_id !== action.payload.menu_id);
        }
      }
      persist(state.items);
    },
    removeFromCart(state, action: PayloadAction<string>) {
      state.items = state.items.filter((i) => i.menu_id !== action.payload);
      persist(state.items);
    },
    clearCart(state) {
      state.items = [];
      persist(state.items);
    },
  },
});

export const { addToCart, updateQuantity, removeFromCart, clearCart } = cartSlice.actions;
export default cartSlice.reducer;
