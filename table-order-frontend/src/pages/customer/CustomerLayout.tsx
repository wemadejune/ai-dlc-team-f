import { NavLink, Outlet } from 'react-router-dom';
import { useAppSelector } from '../../store/hooks';
import styles from './CustomerLayout.module.css';

export default function CustomerLayout() {
  const cartCount = useAppSelector((s) => s.cart.items.reduce((sum, i) => sum + i.quantity, 0));

  return (
    <div className={styles.layout}>
      <main className={styles.main}><Outlet /></main>
      <nav className={styles.nav}>
        <NavLink to="/customer/menu" className={({ isActive }) => `${styles.tab} ${isActive ? styles.active : ''}`}>🍽 메뉴</NavLink>
        <NavLink to="/customer/cart" className={({ isActive }) => `${styles.tab} ${isActive ? styles.active : ''}`}>🛒 장바구니{cartCount > 0 && <span className={styles.badge}>{cartCount}</span>}</NavLink>
        <NavLink to="/customer/orders" className={({ isActive }) => `${styles.tab} ${isActive ? styles.active : ''}`}>📋 주문내역</NavLink>
      </nav>
    </div>
  );
}
