import { useEffect } from 'react';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { fetchSessionOrders } from '../../store/orderSlice';
import styles from './OrderHistoryPage.module.css';

export default function OrderHistoryPage() {
  const dispatch = useAppDispatch();
  const { orders, sessionId } = useAppSelector((s) => s.order);
  const tableId = useAppSelector((s) => s.auth.tableId);
  const tableToken = useAppSelector((s) => s.auth.tableToken);

  useEffect(() => {
    if (sessionId) dispatch(fetchSessionOrders(sessionId));
  }, [dispatch, sessionId]);

  useEffect(() => {
    if (!tableId || !tableToken) return;
    const es = new EventSource(`/api/sse/table/${tableId}?token=${tableToken}`);
    es.addEventListener('order_status', () => {
      if (sessionId) dispatch(fetchSessionOrders(sessionId));
    });
    return () => es.close();
  }, [dispatch, tableId, tableToken, sessionId]);

  const statusLabel: Record<string, string> = { pending: '대기중', preparing: '준비중', completed: '완료' };
  const statusClass: Record<string, string> = { pending: styles.pending, preparing: styles.preparing, completed: styles.completed };

  return (
    <div className={styles.container}>
      <h2 className={styles.title}>주문 내역</h2>
      {orders.length === 0 ? (
        <p className={styles.empty}>주문 내역이 없습니다</p>
      ) : (
        <div className={styles.list}>
          {orders.map((order) => (
            <div key={order.id} className={styles.card}>
              <div className={styles.header}>
                <span>주문 #{order.order_number}</span>
                <span className={`${styles.status} ${statusClass[order.status] || ''}`}>{statusLabel[order.status] || order.status}</span>
              </div>
              <div className={styles.items}>
                {order.items.map((item) => (
                  <div key={item.id} className={styles.item}>
                    <span>{item.menu_name} × {item.quantity}</span>
                    <span className={statusClass[item.status] || ''}>{statusLabel[item.status]}</span>
                    <span>{(item.unit_price * item.quantity).toLocaleString()}원</span>
                  </div>
                ))}
              </div>
              <div className={styles.total}>{order.total_amount.toLocaleString()}원</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
