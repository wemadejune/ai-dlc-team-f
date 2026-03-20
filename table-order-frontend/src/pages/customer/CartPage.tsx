import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { updateQuantity, removeFromCart, clearCart } from '../../store/cartSlice';
import { useNavigate } from 'react-router-dom';
import styles from './CartPage.module.css';

export default function CartPage() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { items } = useAppSelector((s) => s.cart);
  const total = items.reduce((sum, i) => sum + i.price * i.quantity, 0);

  if (items.length === 0) {
    return <div className={styles.empty}><p>장바구니가 비어있습니다</p></div>;
  }

  return (
    <div className={styles.container}>
      <h2 className={styles.title}>장바구니</h2>
      <div className={styles.list}>
        {items.map((item) => (
          <div key={item.menu_id} className={styles.item}>
            <div className={styles.itemInfo}>
              <span className={styles.name}>{item.menu_name}</span>
              <span className={styles.price}>{(item.price * item.quantity).toLocaleString()}원</span>
            </div>
            <div className={styles.controls}>
              <button className={styles.qtyBtn} onClick={() => dispatch(updateQuantity({ menu_id: item.menu_id, quantity: item.quantity - 1 }))}>−</button>
              <span className={styles.qty}>{item.quantity}</span>
              <button className={styles.qtyBtn} onClick={() => dispatch(updateQuantity({ menu_id: item.menu_id, quantity: item.quantity + 1 }))}>+</button>
              <button className={styles.removeBtn} onClick={() => dispatch(removeFromCart(item.menu_id))}>삭제</button>
            </div>
          </div>
        ))}
      </div>
      <div className={styles.footer}>
        <button className={styles.clearBtn} onClick={() => dispatch(clearCart())}>비우기</button>
        <div className={styles.total}>합계: {total.toLocaleString()}원</div>
        <button className={styles.orderBtn} onClick={() => navigate('/customer/order-confirm')}>주문하기</button>
      </div>
    </div>
  );
}
