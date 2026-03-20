import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../api/client';
import type { StaffCall } from '../types';

interface CallState { pending: StaffCall[]; loading: boolean; }

const initialState: CallState = { pending: [], loading: false };

export const createCall = createAsyncThunk('call/create', async (data: { store_id: string; table_id: string; session_id: string }) => {
  const res = await api.post<StaffCall>('/calls', data);
  return res.data;
});

export const confirmCall = createAsyncThunk('call/confirm', async (callId: string) => {
  await api.patch(`/calls/${callId}/confirm`);
  return callId;
});

export const fetchPendingCalls = createAsyncThunk('call/fetchPending', async (storeId: string) => {
  const res = await api.get<StaffCall[]>(`/stores/${storeId}/calls/pending`);
  return res.data;
});

const callSlice = createSlice({
  name: 'call',
  initialState,
  reducers: {
    addCallFromSSE(state, action) { state.pending.push(action.payload); },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchPendingCalls.fulfilled, (state, action) => { state.pending = action.payload; })
      .addCase(confirmCall.fulfilled, (state, action) => {
        state.pending = state.pending.filter((c) => c.id !== action.payload);
      })
      .addCase(createCall.fulfilled, (state, action) => { state.pending.push(action.payload); });
  },
});

export const { addCallFromSSE } = callSlice.actions;
export default callSlice.reducer;
