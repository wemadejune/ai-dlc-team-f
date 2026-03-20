import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../api/client';
import type { TokenResponse } from '../types';

interface AuthState {
  adminToken: string | null;
  tableToken: string | null;
  storeId: string | null;
  tableId: string | null;
  tableNumber: number | null;
  loading: boolean;
  error: string | null;
}

const initialState: AuthState = {
  adminToken: localStorage.getItem('admin_token'),
  tableToken: localStorage.getItem('table_token'),
  storeId: localStorage.getItem('store_id'),
  tableId: localStorage.getItem('table_id'),
  tableNumber: Number(localStorage.getItem('table_number')) || null,
  loading: false,
  error: null,
};

export const signup = createAsyncThunk('auth/signup', async (data: { store_name: string; username: string; password: string }) => {
  const res = await api.post('/auth/signup', data);
  return res.data;
});

export const adminLogin = createAsyncThunk('auth/adminLogin', async (data: { store_name: string; password: string }) => {
  const res = await api.post<{ access_token: string; store_id: string }>('/auth/admin/login', data);
  return { token: res.data.access_token, store_id: res.data.store_id };
});

export const tableAuth = createAsyncThunk('auth/tableAuth', async (data: { store_id: string; table_number: number; password: string }) => {
  const res = await api.post<{ access_token: string; table_id: string }>('/auth/table', data);
  return { token: res.data.access_token, store_id: data.store_id, table_id: res.data.table_id, table_number: data.table_number };
});

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    adminLogout(state) {
      state.adminToken = null;
      state.storeId = null;
      localStorage.removeItem('admin_token');
      localStorage.removeItem('store_id');
    },
    setTableId(state, action) {
      state.tableId = action.payload;
      localStorage.setItem('table_id', action.payload);
    },
    clearError(state) { state.error = null; },
  },
  extraReducers: (builder) => {
    builder
      .addCase(adminLogin.pending, (state) => { state.loading = true; state.error = null; })
      .addCase(adminLogin.fulfilled, (state, action) => {
        state.loading = false;
        state.adminToken = action.payload.token;
        state.storeId = action.payload.store_id;
        localStorage.setItem('admin_token', action.payload.token);
        localStorage.setItem('store_id', action.payload.store_id);
      })
      .addCase(adminLogin.rejected, (state, action) => { state.loading = false; state.error = action.error.message || '로그인 실패'; })
      .addCase(tableAuth.pending, (state) => { state.loading = true; state.error = null; })
      .addCase(tableAuth.fulfilled, (state, action) => {
        state.loading = false;
        state.tableToken = action.payload.token;
        state.storeId = action.payload.store_id;
        state.tableId = action.payload.table_id;
        state.tableNumber = action.payload.table_number;
        localStorage.setItem('table_token', action.payload.token);
        localStorage.setItem('store_id', action.payload.store_id);
        localStorage.setItem('table_id', action.payload.table_id);
        localStorage.setItem('table_number', String(action.payload.table_number));
      })
      .addCase(tableAuth.rejected, (state, action) => { state.loading = false; state.error = action.error.message || '인증 실패'; });
  },
});

export const { adminLogout, setTableId, clearError } = authSlice.actions;
export default authSlice.reducer;
