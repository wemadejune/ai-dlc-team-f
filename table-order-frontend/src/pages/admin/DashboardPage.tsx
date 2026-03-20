import { useEffect } from 'react';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { fetchTables } from '../../store/tableSlice';
import { fetchPendingCalls, confirmCall } from '../../store/callSlice';
import { fetchSessionOrders, updateItemStatus, deleteOrder } from '../../store/orderSlice';
import { endSession } from '../../store/tableSlice';
import styles from './DashboardPage.module.css';

export default function DashboardPage() {
  const dispatch = useAppDispatch();
  const storeId = useAppSelector((s) => s.auth.storeId);
  const { tables } = useAppSelector((s) => s.table);
  const { pending } = useAppSelector((s) => s.call);
  const { orders } = useAppSelector((s) => s.order);

  useEffect(() => {
    if (!storeId) return;
    dispatch(fetchTables(storeId));
    dispatch(fetchPendingCalls(storeId));

    const es = new EventSource(`/api/sse/admin/${storeId}?token=${localStorage.getItem('admin_token')}`);
    es.addEventListener('new_order', () => { dispatch(fetchTables(storeId)); });
    es.addEventListener('staff_call', () => { dispatch(fetchPendingCalls(storeId)); });
    return () => es.close();
  }, [dispatch, storeId]);

  const handleTableClick = (sessionId: string | null) => {
    if (sessionId) dispatch(fetchSessionOrders(sessionId));
  };

  const handleStatusChange = (itemId: string, status: string) => {
    dispatch(updateItemStatus({ itemId, status }));
  };

  const handleEndSession = (tableId: string) => {
    if (confirm('이용 완료 처리하시겠습니까?')) dispatch(endSession(tableId));
  };

  const handleDeleteOrder = (orderId: string) => {
    if (confirm('주문을 삭제하시겠습니까?')) dispatch(deleteOrder(orderId));
  };

  const handleConfirmCall = (callId: string) => {
    dispatch(confirmCall(callId));
  };

  const statusLabel: Record<string, string> = { pending: '대기중', preparing: '준비중', completed: '완료' };
  const nextStatus: Record<string, string> = { pending: 'preparing', preparing: 'completed' };

  return (
    <div className={styles.container}>
      {pending.length > 0 && (
        <div className={styles.callBar}>
          🔔 직원 호출 {pending.length}건
          {pending.map((c) => (
            <button key={c.id} className={styles.callBtn} onClick={() => handleConfirmCall(c.id)}>
              테이블 확인
            </button>
          ))}
        </div>
      )}

      <h2 className={styles.title}>주문 대시보드</h2>
      <div className={styles.grid}>
        {tables.map((table) => (
          <div key={table.id} className={`${styles.card} ${table.current_session_id ? styles.active : ''}`} onClick={() => handleTableClick(table.current_session_id)}>
            <div className={styles.cardHeader}>
              <span className={styles.tableNum}>테이블 {table.table_number}</span>
              {table.current_session_id && (
                <button className={styles.endBtn} onClick={(e) => { e.stopPropagation(); handleEndSession(table.id); }}>이용완료</button>
              )}
            </div>
            {!table.current_session_id && <p className={styles.empty}>비어있음</p>}
          </div>
        ))}
      </div>

      {orders.length > 0 && (
        <div className={styles.orderPanel}>
          <h3>주문 상세</h3>
          {orders.map((order) => (
            <div key={order.id} className={styles.orderCard}>
              <div className={styles.orderHeader}>
                <span>#{order.order_number} - {statusLabel[order.status] || order.status}</span>
                <div>
                  <button className={styles.deleteBtn} onClick={() => handleDeleteOrder(order.id)}>삭제</button>
                </div>
              </div>
              {order.items.map((item) => (
                <div key={item.id} className={styles.orderItem}>
                  <span>{item.menu_name} × {item.quantity}</span>
                  <span>{statusLabel[item.status] || item.status}</span>
                  {nextStatus[item.status] && (
                    <button className={styles.statusBtn} onClick={() => handleStatusChange(item.id, nextStatus[item.status])}>
                      → {statusLabel[nextStatus[item.status]]}
                    </button>
                  )}
                </div>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
