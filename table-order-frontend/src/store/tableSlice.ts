import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../api/client';
import type { Table } from '../types';

interface TableState { tables: Table[]; loading: boolean; }

const initialState: TableState = { tables: [], loading: false };

export const fetchTables = createAsyncThunk('table/fetch', async (storeId: string) => {
  const res = await api.get<Table[]>(`/stores/${storeId}/tables`);
  return res.data;
});

export const setupTable = createAsyncThunk('table/setup', async (data: { storeId: string; table_number: number; password: string }) => {
  const res = await api.post<Table>(`/stores/${data.storeId}/tables`, { table_number: data.table_number, password: data.password });
  return res.data;
});

export const endSession = createAsyncThunk('table/endSession', async (tableId: string) => {
  await api.post(`/tables/${tableId}/end-session`);
  return tableId;
});

export const moveTable = createAsyncThunk('table/move', async (data: { tableId: string; toTableId: string }) => {
  await api.post(`/tables/${data.tableId}/move`, { to_table_id: data.toTableId });
  return data;
});

const tableSlice = createSlice({
  name: 'table',
  initialState,
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchTables.pending, (state) => { state.loading = true; })
      .addCase(fetchTables.fulfilled, (state, action) => { state.loading = false; state.tables = action.payload; })
      .addCase(fetchTables.rejected, (state) => { state.loading = false; })
      .addCase(setupTable.fulfilled, (state, action) => { state.tables.push(action.payload); })
      .addCase(endSession.fulfilled, (state, action) => {
        const t = state.tables.find((t) => t.id === action.payload);
        if (t) t.current_session_id = null;
      });
  },
});

export default tableSlice.reducer;
