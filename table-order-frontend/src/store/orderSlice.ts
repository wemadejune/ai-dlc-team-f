import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../api/client';
import type { Order } from '../types';

interface OrderState {
  orders: Order[];
  loading: boolean;
  lastOrderNumber: number | null;
  sessionId: string | null;
}

const initialState: OrderState = { orders: [], loading: false, lastOrderNumber: null, sessionId: null };

export const createOrder = createAsyncThunk('order/create', async (data: {
  store_id: string; table_id: string; session_id?: string | null;
  items: { menu_id: string; quantity: number }[];
}) => {
  const res = await api.post<Order>('/orders', data);
  return res.data;
});

export const fetchSessionOrders = createAsyncThunk('order/fetchSession', async (sessionId: string) => {
  const res = await api.get<Order[]>(`/sessions/${sessionId}/orders`);
  return res.data;
});

export const updateItemStatus = createAsyncThunk('order/updateItemStatus', async (data: { itemId: string; status: string }) => {
  await api.patch(`/order-items/${data.itemId}/status`, { status: data.status });
  return data;
});

export const deleteOrder = createAsyncThunk('order/delete', async (orderId: string) => {
  await api.delete(`/orders/${orderId}`);
  return orderId;
});

const orderSlice = createSlice({
  name: 'order',
  initialState,
  reducers: {
    addOrderFromSSE(state, action) { state.orders.unshift(action.payload); },
    clearOrders(state) { state.orders = []; state.lastOrderNumber = null; },
  },
  extraReducers: (builder) => {
    builder
      .addCase(createOrder.pending, (state) => { state.loading = true; })
      .addCase(createOrder.fulfilled, (state, action) => {
        state.loading = false;
        state.lastOrderNumber = action.payload.order_number;
        state.sessionId = action.payload.session_id;
        state.orders.push(action.payload);
      })
      .addCase(createOrder.rejected, (state) => { state.loading = false; })
      .addCase(fetchSessionOrders.fulfilled, (state, action) => { state.orders = action.payload; })
      .addCase(updateItemStatus.fulfilled, (state, action) => {
        for (const order of state.orders) {
          const item = order.items.find((i) => i.id === action.payload.itemId);
          if (item) {
            item.status = action.payload.status;
            if (order.items.every((i) => i.status === 'completed')) order.status = 'completed';
            break;
          }
        }
      })
      .addCase(deleteOrder.fulfilled, (state, action) => {
        state.orders = state.orders.filter((o) => o.id !== action.payload);
      });
  },
});

export const { addOrderFromSSE, clearOrders } = orderSlice.actions;
export default orderSlice.reducer;
