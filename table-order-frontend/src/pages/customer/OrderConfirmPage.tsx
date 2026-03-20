import { useEffect, useState } from 'react';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { createOrder } from '../../store/orderSlice';
import { clearCart } from '../../store/cartSlice';
import { useNavigate } from 'react-router-dom';
import styles from './OrderConfirmPage.module.css';

export default function OrderConfirmPage() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { items } = useAppSelector((s) => s.cart);
  const { storeId, tableId } = useAppSelector((s) => s.auth);
  const { loading, lastOrderNumber } = useAppSelector((s) => s.order);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const total = items.reduce((sum, i) => sum + i.price * i.quantity, 0);

  useEffect(() => {
    if (success) {
      const timer = setTimeout(() => navigate('/customer/menu'), 5000);
      return () => clearTimeout(timer);
    }
  }, [success, navigate]);

  const handleOrder = async () => {
    if (!storeId || !tableId) return;
    setError(null);
    const result = await dispatch(createOrder({
      store_id: storeId, table_id: tableId,
      items: items.map((i) => ({ menu_id: i.menu_id, quantity: i.quantity })),
    }));
    if (createOrder.fulfilled.match(result)) {
      dispatch(clearCart());
      setSuccess(true);
    } else {
      setError('주문에 실패했습니다. 다시 시도해주세요.');
    }
  };

  if (success) {
    return (
      <div className={styles.success}>
        <div className={styles.checkmark}>✓</div>
        <h2>주문 완료!</h2>
        <p>주문번호: {lastOrderNumber}</p>
        <p className={styles.redirect}>5초 후 메뉴 화면으로 이동합니다...</p>
      </div>
    );
  }

  return (
    <div className={styles.container}>
      <h2 className={styles.title}>주문 확인</h2>
      <div className={styles.list}>
        {items.map((item) => (
          <div key={item.menu_id} className={styles.item}>
            <span>{item.menu_name} × {item.quantity}</span>
            <span>{(item.price * item.quantity).toLocaleString()}원</span>
          </div>
        ))}
      </div>
      <div className={styles.total}>합계: {total.toLocaleString()}원</div>
      {error && <p className={styles.error}>{error}</p>}
      <button className={styles.confirmBtn} onClick={handleOrder} disabled={loading}>{loading ? '주문 중...' : '주문 확정'}</button>
      <button className={styles.backBtn} onClick={() => navigate('/customer/cart')}>돌아가기</button>
    </div>
  );
}
