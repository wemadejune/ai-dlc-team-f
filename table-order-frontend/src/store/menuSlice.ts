import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../api/client';
import type { Category, Menu } from '../types';

interface MenuState {
  categories: Category[];
  menus: Menu[];
  loading: boolean;
}

const initialState: MenuState = { categories: [], menus: [], loading: false };

export const fetchCategories = createAsyncThunk('menu/fetchCategories', async (storeId: string) => {
  const res = await api.get<Category[]>(`/stores/${storeId}/categories`);
  return res.data;
});

export const fetchMenus = createAsyncThunk('menu/fetchMenus', async (storeId: string) => {
  const res = await api.get<Menu[]>(`/stores/${storeId}/menus`);
  return res.data;
});

const menuSlice = createSlice({
  name: 'menu',
  initialState,
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchCategories.fulfilled, (state, action) => { state.categories = action.payload; })
      .addCase(fetchMenus.pending, (state) => { state.loading = true; })
      .addCase(fetchMenus.fulfilled, (state, action) => { state.loading = false; state.menus = action.payload; })
      .addCase(fetchMenus.rejected, (state) => { state.loading = false; });
  },
});

export default menuSlice.reducer;
